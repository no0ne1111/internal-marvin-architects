"""Build the initial BFS dataset for GitHub Pages. No third-party dependencies."""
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
    out = [plain(p.get(k)) for k in ("rubrik", "beskrivning", "asciiMath")]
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

def reading_blocks(block):
    p = block.get("egenskaper") or {}
    if p.get("upphavdAv"):
        return []
    out = []
    for key in ("rubrik", "beskrivning", "asciiMath"):
        value = plain(p.get(key))
        if value:
            out.append({"kind": "heading" if key == "rubrik" else "text", "text": value})
    if block.get("format") == "html":
        raw = block.get("data")
        formatted = reading_html(raw)
        if formatted.strip():
            out.append({"kind": "html", "html": formatted})
    elif block.get("data") and block.get("format"):
        out.append({"kind": "omitted", "text": "Figur, formel eller annat originalmaterial – se originalförfattningen."})
    for child in block.get("delblock") or []:
        out.extend(reading_blocks(child))
    footnote = plain(p.get("fotnot"))
    if footnote:
        out.append({"kind": "footnote", "text": footnote})
    return out

def index_sections(node, trail=(), paragraph="", out=None):
    if out is None:
        out = []
    p = node.get("egenskaper") or {}
    if p.get("upphavdAv"):
        return out
    heading = plain(p.get("rubrik"))
    if heading:
        trail = (*trail, heading)
    paragraph = p.get("paragraf") or paragraph
    blocks = node.get("block") or []
    texts = [s for b in blocks for s in block_text(b)]
    reading = [s for b in blocks for s in reading_blocks(b)]
    if texts:
        out.append({"paragraph": paragraph, "heading": " / ".join(trail),
                    "category": node.get("kategori"), "text": "\n".join(texts),
                    "reading": reading})
    for child in node.get("underavsnitt") or []:
        index_sections(child, trail, paragraph, out)
    return out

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
        sections = index_sections(doc)
        if not sections or not any(s["paragraph"] for s in sections):
            raise ValueError(f"{family}: empty searchable sections")
        filename = "BFS"+family.replace(":","-")+".json"
        write(out/filename,doc)
        records.append({"id":"BFS "+family,"title":label,"officialTitle":root["titel"],
                        "version":selected["forfattning"],"effective":selected["ikraft"],
                        "source":selected["dokumentlank"],"baseSource":root["dokumentlank"],
                        "sources":[{"id":r["forfattning"],"url":r.get("dokumentlank"),"corrections":r.get("rattelseblad")} for r in sorted(eligible,key=number)],
                        "file":filename,"sections":len(sections),"sha256":hashlib.sha256((out/filename).read_bytes()).hexdigest()})
        search.extend({"id":"BFS "+family,**s} for s in sections)
        upcoming.extend({"id":r["forfattning"],"title":label,"effective":r["ikraft"],"source":r.get("dokumentlank")} for r in future)
        print(f'{family}: {selected["forfattning"]}, {len(sections)} searchable sections',flush=True)
        time.sleep(0.5)
    write(out/"search.json",search)
    write(out/"catalog.json",{"schema":1,"checkedAt":NOW.isoformat(),"scope":"initial-11-families","documents":records,"upcoming":sorted(upcoming,key=lambda r:r["effective"])})
    print(f"Built {len(records)} documents, {len(search)} searchable sections and {len(upcoming)} future amendments.")
if __name__ == "__main__":
    main()
