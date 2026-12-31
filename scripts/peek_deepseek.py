import json
from pathlib import Path

deepseek_dir = Path("raw/deepseek")
json_files = list(deepseek_dir.rglob("*.json"))

if not json_files:
    print("Aucun fichier .json trouvé dans raw/deepseek/")
    raise SystemExit

fichier = json_files[0]
print(f"Inspection de : {fichier}")
data = json.loads(fichier.read_text(encoding="utf-8"))

if isinstance(data, list):
    print(f"Type : liste de {len(data)} élément(s)")
    print("Aperçu du 1er élément :")
    print(json.dumps(data[0], indent=2, ensure_ascii=False)[:1200])
elif isinstance(data, dict):
    print("Type : dictionnaire, clés :", list(data.keys()))
    premiere_cle = list(data.keys())[0]
    print(f"Aperçu de '{premiere_cle}' :")
    print(json.dumps(data[premiere_cle], indent=2, ensure_ascii=False)[:1200])