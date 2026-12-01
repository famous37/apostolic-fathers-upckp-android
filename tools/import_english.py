"""Import the public-domain Lightfoot–Harmer corpus before Android packaging.
Use --source to reuse a verified local copy; fail closed if sections are missing.
"""
import argparse
import json
import pathlib
import re
import urllib.request

URL = "https://www.ccel.org/ccel/l/lightfoot/fathers/cache/fathers.txt"
p = argparse.ArgumentParser()
p.add_argument("--source", type=pathlib.Path)
args = p.parse_args()
if args.source:
    raw = args.source.read_bytes()
else:
    req = urllib.request.Request(URL, headers={"User-Agent": "ApostolicFathers/2.0 (public domain corpus import)"})
    with urllib.request.urlopen(req, timeout=60) as response:
        raw = response.read(2_000_000)
text = raw.decode("utf-8-sig").replace("\r\n", "\n")
if "Public Domain" not in text[:1500] or len(text) < 300_000:
    raise SystemExit("Unexpected CCEL source")
# Match headings on their own line, including the two-line Didache title.
spec = [
    (4, 8, "First Epistle to the Corinthians (1 Clement)", "THE FIRST EPISTLE OF CLEMENT TO THE CORINTHIANS", r"1 Clem\. 65"),
    (7, 8, "Second Clement (ancient anonymous homily)", "AN ANCIENT HOMILY BY AN UNKNOWN AUTHOR OTHERWISE KNOWN AS SECOND CLEMENT", r"2 Clem\. 20"),
    (11, 23, "Epistle to the Ephesians", "THE EPISTLE OF IGNATIUS TO THE EPHESIANS", r"IgnEph\. 21"),
    (15, 23, "Epistle to the Magnesians", "THE EPISTLE OF IGNATIUS TO THE MAGNESIANS", r"IgnMagn\. 15"),
    (17, 23, "Epistle to the Trallians", "THE EPISTLE OF IGNATIUS TO THE TRALLIANS", r"IgnTrall\. 13"),
    (19, 23, "Epistle to the Romans", "THE EPISTLE OF IGNATIUS TO THE ROMANS", r"IgnRom\. 10"),
    (13, 23, "Epistle to the Philadelphians", "THE EPISTLE OF IGNATIUS TO THE PHILADELPHIANS", r"IgnPhld\. 11"),
    (22, 23, "Epistle to the Smyrnaeans", "THE EPISTLE OF IGNATIUS TO THE SMYRNAEANS", r"IgnSmyrn\. 13"),
    (21, 23, "Epistle to Polycarp", "THE EPISTLE OF IGNATIUS TO POLYCARP", r"IgnPol\. 8"),
    (30, 31, "Epistle to the Philippians", "THE EPISTLE OF POLYCARP", r"PolPhil\. 14"),
    (29, 31, "The Martyrdom of Polycarp", "THE LETTER OF THE SMYRNAEANS OR THE MARTYRDOM OF POLYCARP", r"MartPol\. 22"),
    (1, -1, "Didache: The Teaching of the Twelve Apostles", "THE TEACHING OF THE LORD TO THE GENTILES BY THE TWELVE APOSTLES (also known as\nDIDACHE)", r"Did\. 16"),
    (33, -1, "The Epistle of Barnabas", "THE EPISTLE OF BARNABAS", r"Barn\. 21"),
    (35, -1, "The Shepherd of Hermas", "THE SHEPHERD OF HERMAS", r"Parable\s+10|Similitude\s+10|Herm\.Sim\s+10"),
]
end_heading = "THE EPISTLE TO DIOGNETUS"
def heading_offset(heading):
    pattern = r"(?m)^[ \t]*" + re.escape(heading).replace(r"\ ", r"[ \t]+").replace("\\\n", r"\n[ \t]*") + r"[ \t]*$"
    matches = list(re.finditer(pattern, text))
    if len(matches) != 1:
        raise SystemExit(f"Expected one heading {heading!r}, got {len(matches)}")
    return matches[0]
heads = [heading_offset(s[3]) for s in spec] + [heading_offset(end_heading)]
if any(a.end() >= b.start() for a,b in zip(heads, heads[1:])):
    raise SystemExit("Sections out of order")
chapter = re.compile(r"^(?:(?:[12] Clem\.|Ign\w+\.|PolPhil\.|MartPol\.|Did\.|Barn\.)\s+(?:\d+|Prologue)|(?:Vision|Mandate|Similitude|Parable)\s+\d+|Herm\.(?:Vis|Mand|Sim).*)$")
def format_text(section):
    paragraphs, pending = [], []
    def flush():
        if pending:
            paragraphs.append(" ".join(pending))
            pending.clear()
    for line in section.splitlines():
        line = line.strip()
        if not line or re.fullmatch(r"_+", line):
            flush()
        elif chapter.fullmatch(line):
            flush()
            paragraphs.append(line)
        else:
            pending.append(line)
    flush()
    return "\n\n".join(paragraphs)
works = {}
for i, (id, parent, title, _, final_chapter) in enumerate(spec):
    section = text[heads[i].end():heads[i+1].start()]
    if not re.search(final_chapter, section, flags=re.I) or len(section) < 2000:
        raise SystemExit(f"Missing final chapter or truncated text: {title}")
    works[id] = dict(id=id, parent=parent, title=title, text=format_text(section))
groups = {
    8: "St Clement of Rome",
    23: "St Ignatius of Antioch",
    31: "St Polycarp of Smyrna",
}
books = [works[1]]
for group, title in groups.items():
    books.append(dict(id=group, parent=-1, title=title, text=""))
    books.extend(w for w in works.values() if w["parent"] == group)
books.extend([works[33], works[35]])
assert len([w for w in books if w["text"]]) == 14
output = pathlib.Path(__file__).resolve().parents[1] / "app/src/main/assets/data-en.js"
output.write_text("window.BOOKS_EN = " + json.dumps(books, ensure_ascii=False) + ";\n", encoding="utf-8")
print(f"Imported 14 works; {output.stat().st_size} bytes")
