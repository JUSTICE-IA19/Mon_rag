import re
import streamlit as st
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_ollama import OllamaLLM

st.set_page_config(page_title="Mon RAG Local", page_icon="🤖")
st.title("🤖 Mon assistant RAG local")

def nettoyer_texte(texte: str) -> str:
    match = re.search(r'"content"\s*:\s*"(.*?)"(?:,|\})', texte, re.DOTALL)
    if match:
        texte = match.group(1)
    texte = texte.replace(r'\n', '\n').replace(r'\"', '"')
    texte = re.sub(r'\{.*?"type"\s*:\s*".*?"\s*,?', '', texte)
    texte = re.sub(
        r'"(id|parent_id|role|status|thinking_enabled|search_enabled|accumulated_token_usage|inserted_at)"\s*:\s*[^,}\]]+,?',
        '',
        texte,
    )
    return texte.strip(' ,{}[]"')

@st.cache_resource
def charger_rag():
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vector_db = Chroma(
        persist_directory=r"C:\Users\DELL\Documents\projet_ia\vector_db",
        embedding_function=embeddings,
    )
    llm = OllamaLLM(model="llama3.2:latest")
    return vector_db, llm

vector_db, llm = charger_rag()

with st.sidebar:
    st.header("Réglages")
    k_docs = st.slider("Nombre d'extraits (k)", min_value=2, max_value=12, value=8)
    if st.button("Effacer la conversation"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("Voir les extraits sources"):
                for i, src in enumerate(msg["sources"], 1):
                    st.markdown(f"**{i}. [{src['source']}]** {src['texte']}...")

if prompt_user := st.chat_input("Pose une question à ton historique..."):
    st.session_state.messages.append({"role": "user", "content": prompt_user})
    with st.chat_message("user"):
        st.markdown(prompt_user)

    with st.chat_message("assistant"):
        with st.spinner("Recherche dans la base et rédaction..."):
            results = vector_db.similarity_search(prompt_user, k=k_docs)

            sources_affichables = [
                {
                    "source": doc.metadata.get("source", "inconnu"),
                    "texte": nettoyer_texte(doc.page_content)[:250].replace("\n", " "),
                }
                for doc in results
            ]

            contexte = "\n\n".join(
                f"[{doc.metadata.get('source', 'inconnu')}] {nettoyer_texte(doc.page_content)[:800]}"
                for doc in results
            )

            prompt_complet = f"""Tu es un assistant personnel. Réponds en français à la question en te basant UNIQUEMENT sur les extraits ci-dessous.
Si l'information n'est pas dans les extraits, dis-le simplement.

Extraits :
{contexte}

Question : {prompt_user}
Réponse :"""

            reponse = llm.invoke(prompt_complet)
            st.markdown(reponse)

            with st.expander("Voir les extraits sources"):
                for i, src in enumerate(sources_affichables, 1):
                    st.markdown(f"**{i}. [{src['source']}]** {src['texte']}...")

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": reponse,
            "sources": sources_affichables,
        }
    )