import json
import os
import time
from pathlib import Path
from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma

load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    print("GOOGLE_API_KEY manquante dans .env")
    raise SystemExit

chunks_path = Path("processed/chunks.jsonl")
persist_dir = "vector_db"

if not chunks_path.exists():
    print("Fichier introuvable : processed/chunks.jsonl")
    raise SystemExit

docs = []
with chunks_path.open("r", encoding="utf-8") as f:
    for line in f:
        if not line.strip():
            continue
        item = json.loads(line)
        docs.append(Document(page_content=item["text"], metadata=item["metadata"]))

if not docs:
    print("Aucun chunk Ã  indexer.")
    raise SystemExit

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

batch_size = 20
vectorstore = None

for i in range(0, len(docs), batch_size):
    if i > 0:
        time.sleep(65)
    batch = docs[i : i + batch_size]
    if vectorstore is None:
        vectorstore = Chroma.from_documents(
            documents=batch,
            embedding=embeddings,
            persist_directory=persist_dir,
            collection_name="memoire_ia",
        )
    else:
        vectorstore.add_documents(batch)
    print(f"IndexÃ© : {min(i + batch_size, len(docs))}/{len(docs)}")

print(f"Base vectorielle prÃªte dans {persist_dir}")

