"""Build the initial BFS dataset for GitHub Pages. No third-party dependencies."""
import base64
import hashlib
import json
import re
import time
import urllib.parse
import urllib.request
from datetime import date, datetime
from html.parser import HTMLParser
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = "https://api.boverket.se/forfattningssamling/v1/forfattningar"
NOW = datetime.now(ZoneInfo("Europe/Stockholm"))
TODAY = NOW.date()
FAMILIES = {
    "2024:4": "Aktsamhet",
    "2024:6": "Bärförmåga, stadga och beständighet",
    "2024:7": "Brandskydd",
    "2024:8": "Hygien, hälsa och miljö",
    "2024:9": "Säkerhet vid användning",
    "2024:10": "Skydd mot buller",
    "2024:11": "Bostäders lämplighet",
    "2024:12": "Tillgänglighet och användbarhet",
    "2024:13": "Krav på tomter",
    "2026:4": "Hållbar mobilitet",
    "2026:9": "Energihushållning och värmeisolering",
}

def get(url):
    for attempt in range(3):
        try:
            request = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "Arkitektur-Databas/1.0"})
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.load(response)
        except (OSError, ValueError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)

def effective(row):
    return date.fromisoformat(row["ikraft"]) <= TODAY and (not row.get("upphavd") or date.fromisoformat(row["upphavd"]) > TODAY)

def number(row):
    m = re.fullmatch(r"BFS (\d{4}):(\d+)", row["forfattning"])
    if not m:
        raise ValueError("Invalid BFS number")
    return tuple(map(int, m.groups()))

class Plain(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skip = 0
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
        if tag in ("br", "p", "div", "li", "tr", "td", "th"):
            self.parts.append(" ")
    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip:
            self.skip -= 1
        if tag in ("p", "div", "li", "tr", "td", "th"):
            self.parts.append(" ")
    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)

def plain(value):
    if not isinstance(value, str):
        return ""
    p = Plain()
    p.feed(value)
    p.close()
    return re.sub(r"\s+", " ", "".join(p.parts)).strip()

def block_text(block):
    p = block.get("egenskaper") or {}
    if p.get("upphavdAv"):
        return []
    out = [plain(p.get(k)) for k in ("rubrik", "beskrivning")]
    if isinstance(p.get("asciiMath"),str):
        out.append(p["asciiMath"])
    if block.get("format") == "html":
        out.append(plain(block.get("data")))
    for child in block.get("delblock") or []:
        out.extend(block_text(child))
    out.append(plain(p.get("fotnot")))
    return [s for s in out if s]

class ReadingHTML(HTMLParser):
    """Preserve text structure but never copy active HTML or remote resources."""
    ALLOWED = {"p", "div", "br", "ul", "ol", "li", "dl", "dt", "dd", "b", "strong",
               "i", "em", "u", "sub", "sup", "table", "thead", "tbody", "tfoot",
               "tr", "td", "th", "caption", "blockquote", "h1", "h2", "h3", "h4", "h5", "h6", "hr"}
    VOID = {"br", "hr"}
    BLOCKED = {"script", "style", "iframe", "object", "embed", "svg", "math", "template"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.stack = []
        self.blocked = []
    def handle_starttag(self, tag, attrs):
        if self.blocked:
            if tag in self.BLOCKED:
                self.blocked.append(tag)
            return
        if tag in self.BLOCKED:
            self.blocked.append(tag)
            return
        if tag == "img":
            self.parts.append('<span>[Bild – se originalförfattningen]</span>')
            return
        if tag not in self.ALLOWED:
            return
        safe = []
        for key, value in attrs:
            if (tag in {"td", "th"} and key in {"colspan", "rowspan"} or tag == "ol" and key == "start" or tag == "li" and key == "value") and value and re.fullmatch(r"[1-9][0-9]{0,2}", value):
                safe.append(f' {key}="{value}"')
        self.parts.append("<" + tag + "".join(safe) + ">")
        if tag not in self.VOID:
            self.stack.append(tag)
    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID and tag != "img":
            self.handle_endtag(tag)
    def handle_endtag(self, tag):
        if self.blocked:
            if tag == self.blocked[-1]:
                self.blocked.pop()
            return
        if tag not in self.stack:
            return
        while self.stack:
            current = self.stack.pop()
            self.parts.append("</" + current + ">")
            if current == tag:
                break
    def handle_data(self, data):
        if not self.blocked:
            self.parts.append(escape(data, quote=False))
    def result(self):
        self.close()
        while self.stack:
            self.parts.append("</" + self.stack.pop() + ">")
        return "".join(self.parts)

def reading_html(value):
    if not isinstance(value, str) or not value.strip():
        return ""
    parser = ReadingHTML()
    parser.feed(value)
    return parser.result()

def image_block(block, assets):
    p = block.get("egenskaper") or {}
    match = re.fullmatch(r"data:image/png;base64,\s*([A-Za-z0-9+/=\s]+)", block.get("data") or "")
    if not match:
        raise ValueError("Unsupported figure encoding; manual source review required")
    raw = base64.b64decode(re.sub(r"\s+", "", match[1]), validate=True)
    if not raw.startswith(b"\x89PNG\r\n\x1a\n") or raw[-12:] != b"\x00\x00\x00\x00IEND\xaeB\x60\x82":
        raise ValueError("Invalid source PNG")
    name = hashlib.sha256(raw).hexdigest()+".png"
    assets.mkdir(parents=True, exist_ok=True)
    (assets/name).write_bytes(raw)
    width, height = p.get("bredd"), p.get("hojd")
    if not all(isinstance(v,int) and not isinstance(v,bool) and v>0 for v in (width,height)):
        raise ValueError("Missing or invalid source figure dimensions")
    return {"kind":"image","src":"data/figures/"+name,"width":width,"height":height,
            "alt":plain(p.get("beskrivning")) or plain(p.get("rubrik")) or "Figur ur Boverkets författning"}

def text_property(key, p):
    value = p.get(key)
    if key == "asciiMath":
        return {"kind":"text","text":value} if isinstance(value,str) and value.strip() else None
    t = plain(value)
    if not t:
        return None
    return {"kind":"heading" if key=="rubrik" else "footnote" if key=="fotnot" else "text",
            "text":t,"html":reading_html(value)}

def cell_fragment(blocks):
    html = []
    for b in blocks:
        if b["kind"] not in {"html","heading","text","footnote"}:
            raise ValueError("Unexpected content in table cell")
        tag = "p"
        body = b.get("html") or escape(b.get("text",""),quote=False)
        html.append("<"+tag+">"+body+"</"+tag+">")
    return "".join(html)

def table_block(block, assets):
    p = block.get("egenskaper") or {}
    rows = block.get("delblock") or []
    if not rows or block.get("data") or len(rows)!=p.get("hojd"):
        raise ValueError("Invalid table row structure")
    width=p.get("bredd")
    if not isinstance(width,int) or width<1:
        raise ValueError("Missing table column count")
    result = ["<table><tbody>"]
    occupied=set()
    for ri,row in enumerate(rows):
        if row.get("typ")!="rad" or row.get("data") or row.get("egenskaper"):
            raise ValueError("Unexpected table row data")
        result.append("<tr>")
        ci=0
        for cell in row.get("delblock") or []:
            if cell.get("typ")!="cell":
                raise ValueError("Invalid table cell")
            cp=cell.get("egenskaper") or {}
            if cp.get("upphavdAv"):
                raise ValueError("Repealed cell requires table review")
            while (ri,ci) in occupied:
                ci+=1
            rs,cs=cp.get("radspann",1),cp.get("kolumnspann",1)
            if not all(isinstance(n,int) and n>=1 for n in (rs,cs)) or ri+rs>len(rows) or ci+cs>width:
                raise ValueError("Invalid table cell spans")
            for r in range(ri,ri+rs):
                for col in range(ci,ci+cs):
                    if (r,col) in occupied:
                        raise ValueError("Overlapping table cells")
                    occupied.add((r,col))
            tag="th" if cp.get("tabellhuvud") else "td"
            attrs=(f' rowspan="{rs}"' if rs>1 else "")+(f' colspan="{cs}"' if cs>1 else "")
            if tag=="th" and cp.get("headerScope") in {"row","col","rowgroup","colgroup"}:
                attrs+=' scope="'+cp["headerScope"]+'"'
            result.append("<"+tag+attrs+">"+cell_fragment(reading_blocks(cell,assets))+"</"+tag+">")
            ci+=cs
        if any((ri,col) not in occupied for col in range(width)):
            raise ValueError("Table row has missing cells")
        result.append("</tr>")
    result.append("</tbody></table>")
    return {"kind":"table","html":"".join(result),"rows":len(rows),"columns":width}

def reading_blocks(block, assets):
    p = block.get("egenskaper") or {}
    if p.get("upphavdAv"):
        return []
    typ=block.get("typ")
    if typ not in {"text","rubrik","listpunkt","figur","formel","tabell","rad","cell"}:
        raise ValueError("Unknown source block type: "+str(typ))
    out=[v for k in ("rubrik","beskrivning","asciiMath") if (v:=text_property(k,p))]
    fmt=block.get("format")
    if typ=="tabell":
        out.append(table_block(block,assets))
    elif fmt=="base64" and typ in {"figur","formel"}:
        out.append(image_block(block,assets))
    elif fmt=="html":
        raw=block.get("data")
        formatted=reading_html(raw)
        if formatted.strip():
            out.append({"kind":"html","html":formatted,**({"role":"listpunkt"} if typ=="listpunkt" else {})})
    else:
        raise ValueError("Unsupported source block format: "+str(fmt))
    if typ!="tabell":
        for child in block.get("delblock") or []:
            out.extend(reading_blocks(child,assets))
    if (v:=text_property("fotnot",p)):
        out.append(v)
    return out

def index_sections(node, assets, trail=(), paragraph="", out=None, division=""):
    if out is None:
        out=[]
    p=node.get("egenskaper") or {}
    if p.get("upphavdAv"):
        return out
    heading=plain(p.get("rubrik"))
    if heading:
        trail=(*trail,heading)
    paragraph=p.get("paragraf") or paragraph
    blocks=node.get("block") or []
    texts=[s for b in blocks for s in block_text(b)]
    reading=[s for b in blocks for s in reading_blocks(b,assets)]
    if (note:=text_property("fotnot",p)):
        texts.append(note["text"])
        reading.append(note)
    if texts or reading:
        # Keep identifiers used by favorites stable; division is a separate source heading.
        out.append({"paragraph":paragraph,"heading":" / ".join(trail),
                    "category":node.get("kategori"),"text":"\n".join(texts),
                    "reading":reading,**({"division":division} if division else {})})
    current_division=division
    for child in node.get("underavsnitt") or []:
        label=plain((child.get("egenskaper") or {}).get("rubrik"))
        if re.match(r"^AVDELNING\s+[IVXLCDM]+\.",label,re.I):
            current_division=label
        index_sections(child,assets,trail,paragraph,out,current_division)
    return out

# Verified against the respective official printed PDF pages on 2026-12-03.
# The API's consolidated version of these families omits commencement/transitional provisions.
REVIEWED_TRANSITIONS = {
    "BFS 2024:4": (2, [
        "1. Denna författning träder i kraft den 1 januari 2025.",
        "2. Kravet på dokumentation av projekteringen i 4 § andra stycket ska dock endast tillämpas om bygg-, rivnings- eller markåtgärderna påbörjats efter den 31 december 2024."
    ]),
    "BFS 2026:6": (1, ["Denna författning träder i kraft den 1 juli 2026."]),
    "BFS 2024:7": (49, [
        "1. Denna författning träder i kraft den 1 juli 2025.",
        "2. Äldre bestämmelser i Boverkets byggregler (2011:6) – föreskrifter och allmänna råd får dock tillämpas i den utsträckning som framgår av punkten 3 i övergångsbestämmelserna till Boverkets föreskrifter (2024:14) om ändring i Boverkets byggregler (2011:6) – föreskrifter och allmänna råd."
    ]),
    "BFS 2025:10": (2, ["Denna författning träder i kraft den 1 december 2025."]),
}

def is_ingress(s):
    return s["paragraph"]=="ingress" or "Ingress" in s["heading"].split(" / ")

def is_transition(s):
    return s["paragraph"]=="overgangsbestammelser" or "Övergångsbestämmelser" in s["heading"].split(" / ")

def version_material(sections, eligible, selected, out):
    if len(eligible)==1:
        return sections, []
    earlier_ingress, earlier_transitions, version_files = [], [], []
    selected_transitions=[]
    for version in sorted(eligible,key=number):
        vid=version["forfattning"]
        selected_version=vid==selected["forfattning"]
        if selected_version:
            original=sections
        else:
            if not version.get("apiHarFulltext"):
                raise ValueError(f"{vid}: older source fulltext unavailable; review required")
            old=get(BASE+"/"+urllib.parse.quote(version["id"],safe="")+"/innehall?filter=fulltext")
            if not isinstance(old,dict) or not old.get("underavsnitt"):
                raise ValueError(f"{vid}: invalid historical source")
            name="versions/"+vid.replace(" ","").replace(":","-")+".json"
            (out/"versions").mkdir(exist_ok=True)
            write(out/name,old)
            version_files.append({"id":vid,"file":name})
            original=index_sections(old,out/"figures")
        ingress=[s for s in original if is_ingress(s)]
        transition=[s for s in original if is_transition(s)]
        ref={"id":vid,"url":version.get("dokumentlank")}
        if not ingress or not ref["url"]:
            raise ValueError(f"{vid}: missing source preamble or PDF")
        if selected_version:
            for s in ingress:
                s["sourceRef"]=ref
        else:
            earlier_ingress.extend({**s,"paragraph":s["paragraph"]+":"+vid,"heading":s["heading"]+" / "+vid,
                                    "sourceRef":ref,"supplemental":True} for s in ingress)
        reviewed=REVIEWED_TRANSITIONS.get(vid)
        if reviewed:
            page,paragraphs=reviewed
            expected=" ".join(" ".join(paragraphs).split())
            if transition and " ".join(" ".join(s["text"] for s in transition).split())!=expected:
                raise ValueError(f"{vid}: API transition differs from reviewed PDF; manual review required")
            ref={**ref,"page":page}
            if not transition:
                target=selected_transitions if selected_version else earlier_transitions
                target.append({"paragraph":"overgangsbestammelser:"+vid,
                               "heading":"Innehåll / Övergångsbestämmelser / "+vid,
                               "category":"rubrik","text":"\n".join(paragraphs),
                               "reading":[{"kind":"text","text":t} for t in paragraphs],
                               "sourceRef":ref,"supplemental":True,"reviewedPDF":True})
        if transition:
            if selected_version:
                for s in transition:
                    s["sourceRef"]=ref
            else:
                earlier_transitions.extend({**s,"paragraph":s["paragraph"]+":"+vid,"heading":s["heading"]+" / "+vid,
                                            "sourceRef":ref,"supplemental":True} for s in transition)
        elif not reviewed:
            raise ValueError(f"{vid}: commencement/transitional text unavailable; manual source review required")
    # Keep every selected API row in its original order, and insert version-specific supplements.
    insert_at=next((i for i,s in enumerate(sections) if is_transition(s) or "Bilagor" in s["heading"].split(" / ")),len(sections))
    result=earlier_ingress+sections[:insert_at]+earlier_transitions+selected_transitions+sections[insert_at:]
    return result,version_files

# Verified literal PDF line-wrap hyphens, not a general spelling correction.
# Source: BFS 2024:7, printed pages 3, 14, 15, 16. The relevant
# advice paragraphs are unchanged in the current BFS 2025:10 consolidation.
PDF_STANDARD_FIXES = {
    "1-6": (3, ["81-58:2018"]),
    "2-40": (14, ["12845:2015", "16925:2018"]),
    "2-41": (14, ["12845:2015", "16925:2018"]),
    "2-43": (15, ["81-72:2020"]),
    "2-44": (16, ["12101-13:2022"]),
    "2-45": (16, ["12101-13:2022"]),
}

def restore_pdf_hyphens(sections, root, selected):
    if root["forfattning"] != "BFS 2024:7":
        return
    if selected["forfattning"] != "BFS 2025:10":
        raise ValueError("Brand: new version requires review of PDF-confirmed standard references")
    for paragraph, (page, numbers) in PDF_STANDARD_FIXES.items():
        rows = [s for s in sections if s["paragraph"]==paragraph and s["category"]=="allmant_rad"]
        if len(rows)!=1:
            raise ValueError(f"{paragraph}: reviewed standard-reference row changed")
        row=rows[0]
        fixes=[]
        for number in numbers:
            old,new="SSEN "+number,"SS-EN "+number
            if row["text"].count(old)!=1:
                raise ValueError(f"{paragraph}: reviewed API discrepancy changed")
            occurrences=sum(b.get("html","").count(old) for b in row["reading"])
            if occurrences!=1:
                raise ValueError(f"{paragraph}: reviewed reading discrepancy changed")
            row["text"]=row["text"].replace(old,new,1)
            for block in row["reading"]:
                if "html" in block:
                    block["html"]=block["html"].replace(old,new)
            fixes.append({"api":old,"original":new})
        row["pdfCorrections"]={"id":root["forfattning"],"url":root["dokumentlank"],"page":page,"fixes":fixes}

def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

def main():
    out = Path("site/data")
    out.mkdir(parents=True, exist_ok=True)
    records, search, upcoming = [], [], []
    for family, label in FAMILIES.items():
        rows = get(BASE+"?"+urllib.parse.urlencode({"grundforfattning":family}))
        rows = [r for r in rows if r.get("grundforfattning") == "BFS "+family]
        roots = [r for r in rows if r.get("forfattning") == "BFS "+family and r.get("typ") == "grundforfattning"]
        if len(roots) != 1 or not effective(roots[0]):
            raise ValueError(f"{family}: missing or repealed base regulation; manual scope review required")
        root = roots[0]
        eligible = [r for r in rows if effective(r) and r.get("typ") in ("grundforfattning","andringsforfattning")]
        selected = max(eligible,key=number)
        future = [r for r in rows if date.fromisoformat(r["ikraft"]) > TODAY]
        if any(number(r)<number(selected) for r in future):
            raise ValueError(f"{family}: interleaved future amendment")
        if not selected.get("apiHarFulltext") or not selected.get("dokumentlank"):
            raise ValueError(f"{family}: missing fulltext or source")
        doc = get(BASE+"/"+urllib.parse.quote(selected["id"],safe="")+"/innehall?filter=fulltext")
        if not isinstance(doc,dict) or not doc.get("underavsnitt"):
            raise ValueError(f"{family}: invalid fulltext")
        sections = index_sections(doc, out/"figures")
        api_count=len(sections)
        sections,version_files=version_material(sections,eligible,selected,out)
        restore_pdf_hyphens(sections,root,selected)
        if not sections or not any(s["paragraph"] for s in sections):
            raise ValueError(f"{family}: empty searchable sections")
        filename = "BFS"+family.replace(":","-")+".json"
        write(out/filename,doc)
        records.append({"id":"BFS "+family,"title":label,"officialTitle":root["titel"],
                        "version":selected["forfattning"],"effective":selected["ikraft"],
                        "source":selected["dokumentlank"],"baseSource":root["dokumentlank"],
                        "sources":[{"id":r["forfattning"],"url":r.get("dokumentlank"),"corrections":r.get("rattelseblad")} for r in sorted(eligible,key=number)],
                        "file":filename,"sections":len(sections),"apiSections":api_count,"versionFiles":version_files,"sha256":hashlib.sha256((out/filename).read_bytes()).hexdigest()})
        search.extend({"id":"BFS "+family,**s} for s in sections)
        upcoming.extend({"id":r["forfattning"],"title":label,"effective":r["ikraft"],"source":r.get("dokumentlank")} for r in future)
        print(f'{family}: {selected["forfattning"]}, {len(sections)} searchable sections',flush=True)
        time.sleep(0.5)
    write(out/"search.json",search)
    write(out/"catalog.json",{"schema":1,"checkedAt":NOW.isoformat(),"scope":"initial-11-families","documents":records,"upcoming":sorted(upcoming,key=lambda r:r["effective"])})
    print(f"Built {len(records)} documents, {len(search)} searchable sections and {len(upcoming)} future amendments.")
if __name__ == "__main__":
    main()
