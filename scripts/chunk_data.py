import json
from pathlib import Path

input_path = Path("processed/deepseek_clean.jsonl")
output_path = Path("processed/chunks.jsonl")

if not input_path.exists():
    print("Fichier introuvable : processed/deepseek_clean.jsonl")
    raise SystemExit

chunk_size = 900
overlap = 150
chunks = []

with input_path.open("r", encoding="utf-8") as f:
    for line_num, line in enumerate(f):
        if not line.strip():
            continue
        record = json.loads(line)
        text = json.dumps(record.get("raw", record), ensure_ascii=False)

        start = 0
        chunk_idx = 0
        while start < len(text):
            end = start + chunk_size
            piece = text[start:end].strip()
            if piece:
                chunks.append({
                    "id": f"deepseek_{line_num}_{chunk_idx}",
                    "text": piece,
                    "metadata": {
                        "source": record.get("source", "deepseek"),
                        "file": record.get("file", "unknown"),
                        "line": line_num,
                        "chunk": chunk_idx,
                    },
                })
            start += max(chunk_size - overlap, 1)
            chunk_idx += 1

with output_path.open("w", encoding="utf-8") as out:
    for c in chunks:
        out.write(json.dumps(c, ensure_ascii=False) + "\n")

print(f"{len(chunks)} chunk(s) écrits dans {output_path}")