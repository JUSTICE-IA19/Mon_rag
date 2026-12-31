import re
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_ollama import OllamaLLM

def nettoyer_texte(texte: str) -> str:
    match = re.search(r'"content"\s*:\s*"(.*?)"(?:,|\})', texte, re.DOTALL)
    if match:
        texte = match.group(1)
    texte = texte.replace(r'\n', '\n').replace(r'\"', '"')
    texte = re.sub(r'\{.*?"type"\s*:\s*".*?"\s*,?', '', texte)
    texte = re.sub(r'"(id|parent_id|role|status|thinking_enabled|search_enabled|accumulated_token_usage|inserted_at)"\s*:\s*[^,}\]]+,?', '', texte)
    return texte.strip(' ,{}[]"')

embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

vector_db = Chroma(
    persist_directory=r"C:\Users\DELL\Documents\projet_ia\vector_db",
    embedding_function=embeddings,
)

# Modèle léger et rapide déjà présent sur ton PC
llm = OllamaLLM(model="llama3.2:latest")

while True:
    query = input("\nTa question (ou 'quit' pour quitter) : ").strip()
    if query.lower() in {"quit", "exit", "q"}:
        break
    if not query:
        continue

    # Recherche élargie à 8 extraits pour donner plus de contexte au modèle
    results = vector_db.similarity_search(query, k=8)

    # Affichage des extraits trouvés pour vérifier la pertinence de la recherche
    print("\n--- Extraits trouvés dans ta base ---")
    for i, doc in enumerate(results, 1):
        source = doc.metadata.get("source", "inconnu")
        extrait = nettoyer_texte(doc.page_content)[:200].replace("\n", " ")
        print(f"{i}. [{source}] {extrait}...")
    print("--------------------------------------\n")

    contexte = "\n\n".join(
        f"[{doc.metadata.get('source', 'inconnu')}] {nettoyer_texte(doc.page_content)[:800]}"
        for doc in results
    )

    prompt = f"""Tu es un assistant personnel. Réponds en français à la question en te basant UNIQUEMENT sur les extraits ci-dessous.
Si l'information n'est pas dans les extraits, dis-le simplement.

Extraits :
{contexte}

Question : {query}
Réponse :"""

    print("Réflexion en cours...\n")
    print(llm.invoke(prompt))