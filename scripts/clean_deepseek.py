import json
from pathlib import Path

raw_dir = Path("raw/deepseek")
out_path = Path("processed/deepseek_clean.jsonl")
out_path.parent.mkdir(parents=True, exist_ok=True)

files = [p for p in raw_dir.rglob("*") if p.is_file() and p.suffix.lower() in {".json", ".jsonl"}]
if not files:
    print("Aucun fichier .json ou .jsonl trouvé dans raw/deepseek/")
    raise SystemExit

records = []

for f in files:
    if f.suffix.lower() == ".jsonl":
        lines = f.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue
            records.append({"source": "deepseek", "file": f.name, "index": i, "raw": obj})
    else:
        data = json.loads(f.read_text(encoding="utf-8"))
        items = data if isinstance(data, list) else [data]
        for i, item in enumerate(items):
            records.append({"source": "deepseek", "file": f.name, "index": i, "raw": item})

with out_path.open("w", encoding="utf-8") as out:
    for r in records:
        out.write(json.dumps(r, ensure_ascii=False) + "\n")

print(f"{len(records)} entrée(s) écrite(s) dans {out_path}")