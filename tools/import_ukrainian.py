"""Import authorized, reviewed UTF-8 Ukrainian primary texts from a local directory.
Files must be named by catalog ID, e.g. 101.txt. No network access or scraping.
Keep paragraph and chapter divisions; omit modern editorial prefaces from inputs.
"""
import argparse, json, pathlib, re
p=argparse.ArgumentParser()
p.add_argument("directory",type=pathlib.Path)
args=p.parse_args()
path=pathlib.Path(__file__).resolve().parents[1]/"app/src/main/assets/data.js"
prefix="window.BOOKS = "
data=path.read_text(encoding="utf-8").strip()
assert data.startswith(prefix)
books=json.loads(data[len(prefix):].rstrip(";"))
works=[b for b in books if b["parent"]!=-1]
assert len(works)==15
for book in works:
    source=args.directory / (str(book["id"])+".txt")
    body=source.read_text(encoding="utf-8-sig").replace("\r\n","\n").replace("\r","\n").strip()
    if len(body)<500 or len(re.findall(r"[А-Яа-яІіЇїЄєҐґ]",body))<200 or "\ufffd" in body:
        raise SystemExit(f"Invalid or empty Ukrainian text: {source}")
    book["text"]=body
    book.pop("url",None)
path.write_text(prefix+json.dumps(books,ensure_ascii=False)+";\n",encoding="utf-8")
print("Imported all 15 Ukrainian texts for offline reading.")
