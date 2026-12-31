import json
from pathlib import Path

BASE_DIR = Path(r"C:\Users\DELL\Documents\projet_ia")
RAW_DIR = BASE_DIR / "raw"
OUT_FILE = BASE_DIR / "processed" / "chunks.jsonl"
OUT_FILE.parent.mkdir(parents=True, exist_ok=True)

CHUNK_SIZE = 1000
chunks = []

def decouper_et_ajouter(texte: str, source: str, nom_fichier: str):
    texte = texte.strip()
    if not texte:
        return
    for i in range(0, len(texte), CHUNK_SIZE):
        morceau = texte[i:i + CHUNK_SIZE].strip()
        if len(morceau) > 50:
            chunks.append({
                "text": morceau,
                "metadata": {"source": source, "file": nom_fichier}
            })

# 1. DeepSeek (déjà nettoyé dans processed\deepseek_clean.jsonl si présent)
ds_clean = BASE_DIR / "processed" / "deepseek_clean.jsonl"
if ds_clean.exists():
    with open(ds_clean, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if line.strip():
                try:
                    data = json.loads(line)
                    txt = data.get("text", data.get("content", str(data)))
                    decouper_et_ajouter(txt, "deepseek", ds_clean.name)
                except Exception:
                    pass

# 2. ChatGPT (conversations.json)
cgpt_dir = RAW_DIR / "chatgpt"
if cgpt_dir.exists():
    for path in cgpt_dir.rglob("*.json"):
        if "conversations" in path.name.lower():
            try:
                data = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
                if isinstance(data, list):
                    for conv in data:
                        mapping = conv.get("mapping", {})
                        messages = []
                        for node in mapping.values():
                            msg = node.get("message")
                            if msg and msg.get("content") and msg["content"].get("parts"):
                                role = msg.get("author", {}).get("role", "unknown")
                                parts = [str(p) for p in msg["content"]["parts"] if isinstance(p, str)]
                                if parts:
                                    messages.append(f"{role.upper()}: {' '.join(parts)}")
                        decouper_et_ajouter("\n".join(messages), "chatgpt", path.name)
            except Exception as e:
                print(f"Erreur lecture {path}: {e}")

# 3. Gemini (fichiers .txt, .json ou .html dans raw\gemini)
gem_dir = RAW_DIR / "gemini"
if gem_dir.exists():
    for path in gem_dir.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".txt", ".json", ".html", ".md"}:
            try:
                txt = path.read_text(encoding="utf-8", errors="ignore")
                decouper_et_ajouter(txt, "gemini", path.name)
            except Exception:
                pass

# 4. Mistral (fichiers .json, .jsonl, .txt dans raw\mistral)
mis_dir = RAW_DIR / "mistral"
if mis_dir.exists():
    for path in mis_dir.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".json", ".jsonl", ".txt", ".md"}:
            try:
                txt = path.read_text(encoding="utf-8", errors="ignore")
                decouper_et_ajouter(txt, "mistral", path.name)
            except Exception:
                pass

with open(OUT_FILE, "w", encoding="utf-8") as f:
    for c in chunks:
        f.write(json.dumps(c, ensure_ascii=False) + "\n")

print(f"Terminé ! {len(chunks)} extraits écrits dans {OUT_FILE}")