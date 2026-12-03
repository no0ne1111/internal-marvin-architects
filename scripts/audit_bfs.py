"""Verify every source section/block against the generated reading dataset.

Checks the downloaded JSON snapshots, not the converter's own output or an
assumed section count. A discrepancy prevents Pages deployment.
"""
import base64
import collections
import copy
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT=Path("site/data")
def normalize(text):
    return " ".join(text.split())

class Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts=[]
        self.tags=collections.Counter()
    def handle_starttag(self,tag,attrs):
        self.tags[tag]+=1
        if tag in {"p","div","br","li","tr","td","th","caption"}:
            self.parts.append(" ")
    def handle_endtag(self,tag):
        if tag in {"p","div","li","tr","td","th","caption"}:
            self.parts.append(" ")
    def handle_data(self,data):
        self.parts.append(data)
    def value(self):
        return normalize("".join(self.parts))

def parse(html):
    p=Text()
    p.feed(html or "")
    p.close()
    return p

CRITICAL={"sub","sup","b","i","u","strong","em"}
def properties(p,keys):
    for k in keys:
        v=p.get(k)
        if isinstance(v,str) and v.strip():
            yield (normalize(v),collections.Counter()) if k=="asciiMath" else (parse(v).value(),parse(v).tags)

def collect(block, counts, tables, figures, lists):
    p=block.get("egenskaper") or {}
    if p.get("upphavdAv"):
        return []
    counts[block["typ"]]+=1
    typ=block["typ"]
    out=list(properties(p,("rubrik","beskrivning","asciiMath")))
    if block.get("format")=="html" and block.get("data"):
        h=parse(block["data"])
        out.append((h.value(),h.tags))
        if typ=="listpunkt":
            lists.append(h.value())
    elif block.get("format")=="base64":
        raw=base64.b64decode(re.sub(r"\s+","",block["data"].split(",",1)[1]),validate=True)
        figures.append((hashlib.sha256(raw).hexdigest(),p.get("bredd"),p.get("hojd")))
    if typ=="tabell":
        table=[]
        for row in block.get("delblock") or []:
            cells=[]
            for cell in row.get("delblock") or []:
                cp=cell.get("egenskaper") or {}
                cp_parts=collect(cell,collections.Counter(),[],[],[])
                cells.append(("th" if cp.get("tabellhuvud") else "td",
                              cp.get("radspann",1),cp.get("kolumnspann",1),
                              normalize(" ".join(t for t,_ in cp_parts))))
            table.append(cells)
        tables.append(table)
    for child in block.get("delblock") or []:
        out.extend(collect(child,counts,tables,figures,lists))
    out.extend(properties(p,("fotnot",)))
    return out

class Grid(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows=[]
        self.cell=None
    def handle_starttag(self,tag,attrs):
        if tag=="tr":
            self.rows.append([])
        elif tag in {"td","th"}:
            a=dict(attrs)
            self.cell=(tag,int(a.get("rowspan",1)),int(a.get("colspan",1)),Text())
        elif self.cell:
            self.cell[3].handle_starttag(tag,attrs)
    def handle_endtag(self,tag):
        if tag in {"td","th"}:
            t,r,c,p=self.cell
            self.rows[-1].append((t,r,c,p.value()))
            self.cell=None
        elif self.cell:
            self.cell[3].handle_endtag(tag)
    def handle_data(self,text):
        if self.cell:
            self.cell[3].handle_data(text)

def expected(raw):
    entries=[]
    counts=collections.Counter()
    divisions=[]
    def walk(node,trail=(),paragraph="",division=""):
        p=node.get("egenskaper") or {}
        if p.get("upphavdAv"):
            return
        heading=parse(p.get("rubrik","")).value()
        if heading:
            trail=trail+(heading,)
        paragraph=p.get("paragraf") or paragraph
        tables,figures,lists=[],[],[]
        parts=[]
        for block in node.get("block") or []:
            parts.extend(collect(block,counts,tables,figures,lists))
        parts.extend(properties(p,("fotnot",)))
        txt=normalize(" ".join(t for t,_ in parts))
        tags=collections.Counter()
        for _,ts in parts:
            tags.update(ts)
        if txt or figures or tables:
            entries.append((paragraph," / ".join(trail),node.get("kategori"),txt,
                            tags,tables,figures,lists,division))
        current=division
        for child in node.get("underavsnitt") or []:
            label=parse((child.get("egenskaper") or {}).get("rubrik","")).value()
            if re.match(r"^AVDELNING\s+[IVXLCDM]+\.",label,re.I):
                current=label
                divisions.append(label)
            walk(child,trail,paragraph,current)
    walk(raw)
    return entries,counts,divisions

def require(condition,message):
    if not condition:
        raise ValueError(message)

VERIFIED_HYPHENS = {
    "1-6": (3, ["81-58:2018"]),
    "2-40": (14, ["12845:2015", "16925:2018"]),
    "2-41": (14, ["12845:2015", "16925:2018"]),
    "2-43": (15, ["81-72:2020"]),
    "2-44": (16, ["12101-13:2022"]),
    "2-45": (16, ["12101-13:2022"]),
}

def original_api_row(row):
    expected=VERIFIED_HYPHENS.get(row["paragraph"]) if row.get("id")=="BFS 2024:7" and row["category"]=="allmant_rad" else None
    info=row.get("pdfCorrections")
    if not expected:
        require(not info,"Unexpected PDF correction")
        return row
    require(bool(info),"Missing reviewed PDF correction")
    page,numbers=expected
    fixes=[{"api":"SSEN "+n,"original":"SS-EN "+n} for n in numbers]
    require(info["id"]=="BFS 2024:7" and info["page"]==page and info["fixes"]==fixes,"PDF correction provenance differs")
    result=copy.deepcopy(row)
    for fix in fixes:
        old,new=fix["api"],fix["original"]
        require(result["text"].count(new)==1 and old not in result["text"],"Incorrect reviewed PDF reference")
        require(sum(b.get("html","").count(new) for b in result["reading"])==1,"Incorrect rendered PDF reference")
        result["text"]=result["text"].replace(new,old,1)
        for block in result["reading"]:
            if "html" in block:
                block["html"]=block["html"].replace(new,old)
    return result

def verify_row(row, exp, label):
    row=original_api_row(row)
    para,heading,category,text,tags,tables,figures,lists,division=exp
    require((row["paragraph"],row["heading"],row["category"])==(para,heading,category),label+": source identity/order changed")
    require(normalize(row["text"])==text,label+": indexed text differs")
    require(row.get("division","")==division,label+": source division lost")
    rendered=[]
    actual_tags=collections.Counter()
    actual_tables,actual_figures,actual_lists=[],[],[]
    for block in row["reading"]:
        kind=block["kind"]
        require(kind in {"html","heading","text","footnote","table","image"},label+": omitted or unknown reading block")
        if kind=="image":
            src=block["src"]
            require(re.fullmatch(r"data/figures/[0-9a-f]{64}\.png",src),label+": unsafe image location")
            path=ROOT.parent/src
            digest=hashlib.sha256(path.read_bytes()).hexdigest()
            require(path.stem==digest,label+": image bytes changed")
            actual_figures.append((digest,block["width"],block["height"]))
            continue
        if "html" in block:
            h=parse(block["html"])
            rendered.append(h.value())
            actual_tags.update(h.tags)
            if kind=="table":
                g=Grid()
                g.feed(block["html"])
                g.close()
                require(g.cell is None,label+": unfinished table cell")
                actual_tables.append(g.rows)
            if block.get("role")=="listpunkt":
                actual_lists.append(h.value())
        else:
            rendered.append(normalize(block.get("text","")))
    require(normalize(" ".join(rendered))==text,label+": rendered text differs")
    require({t:tags[t] for t in CRITICAL}=={t:actual_tags[t] for t in CRITICAL},label+": source character formatting differs")
    require(actual_tables==tables,label+": table cells/headers/spans differ")
    require(actual_figures==figures,label+": source figure missing or changed")
    # Table cells may contain lists in a future source; flag such cases for review.
    require(actual_lists==lists,label+": list items missing or changed")

def main():
    catalog=json.loads((ROOT/"catalog.json").read_text())
    sections=json.loads((ROOT/"search.json").read_text())
    report=[]
    for r in catalog["documents"]:
        raw=json.loads((ROOT/r["file"]).read_text())
        rows=[s for s in sections if s["id"]==r["id"]]
        base=[s for s in rows if not s.get("supplemental")]
        exp,counts,divisions=expected(raw)
        require(len(base)==len(exp)==r["apiSections"],r["id"]+": source section count differs")
        require(len(rows)==r["sections"],r["id"]+": catalog count differs")
        for i,(s,e) in enumerate(zip(base,exp)):
            verify_row(s,e,f'{r["id"]} section {i+1} ({s["paragraph"]})')
        source_ids={s["id"] for s in r["sources"]}
        corrections=[s["pdfCorrections"] for s in rows if s.get("pdfCorrections")]
        if r["id"]=="BFS 2024:7":
            require(len(corrections)==6 and sum(len(x["fixes"]) for x in corrections)==8,r["id"]+": reviewed correction count differs")
            require(all(x["url"]==r["baseSource"] for x in corrections),r["id"]+": correction source URL differs")
        else:
            require(not corrections,r["id"]+": unexpected correction")
        if len(source_ids)>1:
            for src in r["sources"]:
                scoped=[s for s in rows if s.get("sourceRef",{}).get("id")==src["id"]]
                require(any(s["paragraph"].startswith("ingress") for s in scoped),src["id"]+": preamble missing")
                require(any(s["paragraph"].startswith("overgangsbestammelser") for s in scoped),src["id"]+": transition missing")
                require(all(s["sourceRef"]["url"]==src["url"] for s in scoped),src["id"]+": incorrect source reference")
            for version in r["versionFiles"]:
                original=json.loads((ROOT/version["file"]).read_text())
                original_rows,_,_=expected(original)
                for e in original_rows:
                    if e[0] not in {"ingress","overgangsbestammelser"}:
                        continue
                    matches=[s for s in rows if s.get("supplemental") and s.get("sourceRef",{}).get("id")==version["id"] and s["paragraph"]==e[0]+":"+version["id"] and normalize(s["text"])==e[3]]
                    require(bool(matches),version["id"]+": original preamble or transition text lost")
                    verify_row({**matches[0],"paragraph":e[0],"heading":e[1]},e,version["id"]+" supplemental "+e[0])
        report.append({"id":r["id"],"apiSections":len(exp),"sections":len(rows),
                       "blocks":sum(counts.values()),"tables":counts["tabell"],"figures":counts["figur"]+counts["formel"],
                       "listItems":counts["listpunkt"],"divisions":len(divisions),"result":"pass"})
        print(r["id"],"PASS",report[-1],flush=True)
    require(sum(r["sections"] for r in report)==len(sections),"Unaccounted indexed sections")
    (ROOT/"audit.json").write_text(json.dumps({"scope":"API snapshots and reviewed supplements; not exhaustive PDF verification","documents":report},ensure_ascii=False),encoding="utf-8")
    print("SOURCE FIDELITY AUDIT PASSED:",sum(r["apiSections"] for r in report),"API sections;",sum(r["blocks"] for r in report),"source blocks")
if __name__=="__main__":
    main()
