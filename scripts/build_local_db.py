import json
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

chunks_path = r"C:\Users\DELL\Documents\projet_ia\processed\chunks.jsonl"
db_dir = r"C:\Users\DELL\Documents\projet_ia\vector_db"

docs = []
with open(chunks_path, "r", encoding="utf-8") as f:
    for line in f:
        if line.strip():
            item = json.loads(line)
            docs.append(Document(
                page_content=item.get("text", item.get("page_content", "")),
                metadata=item.get("metadata", {})
            ))

print(f"Chargement de {len(docs)} extraits...")

embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

print("Création de la base ChromaDB en local...")
Chroma.from_documents(
    documents=docs,
    embedding=embeddings,
    persist_directory=db_dir
)

print("Terminé ! La base vector_db est prête.")