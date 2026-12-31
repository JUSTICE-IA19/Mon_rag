import json
from pathlib import Path

raw_dir = Path("raw")
files = [p for p in raw_dir.rglob("*") if p.is_file()]

if not files:
    print("Aucun fichier trouvé dans raw/. Ajoute un export puis relance.")
    raise SystemExit

print(f"{len(files)} fichier(s) trouvé(s) :")
for f in files:
    print(f" - {f} ({f.stat().st_size} octets)")
    if f.suffix.lower() == ".json":
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            if isinstance(data, list):
                print(f"   -> JSON liste de {len(data)} élément(s)")
            elif isinstance(data, dict):
                print(f"   -> JSON objet, clés : {list(data.keys())[:8]}")
        except Exception as e:
            print(f"   -> Lecture JSON impossible : {e}")