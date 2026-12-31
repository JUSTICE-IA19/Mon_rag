# Assistant RAG Local (Historique de Chats Unifié)

Assistant IA personnel hébergé en local sous Windows permettant d'interroger son historique de conversations (ChatGPT, DeepSeek, Gemini, Mistral) via une interface web **Streamlit**, en toute confidentialité.

## Technologies utilisées
- **Python** (environnement virtuel `.venv`)
- **Ollama** (`llama3.2`, `qwen2.5`) pour exécuter les modèles localement
- **ChromaDB** comme base de données vectorielle locale
- **Streamlit** pour l'interface graphique

## Structure du projet
- `scripts/build_all_chunks.py` : Découpage et préparation des historiques de chats.
- `scripts/build_profile.py` : Génération d'un résumé de profil via le LLM local.
- `scripts/ask_rag.py` : Interrogation en ligne de commande (terminal).
- `scripts/app_rag.py` : Interface web principale (Streamlit).

> **Confidentialité :** Les dossiers `raw/`, `processed/`, `data/`, `vector_db/` et `.env` sont ignorés via `.gitignore` pour ne jamais être envoyés sur GitHub.

## Lancement
1. Activer l'environnement virtuel : `.\.venv\Scripts\Activate.ps1`
2. Installer les dépendances : `pip install -r requirements.txt`
3. Lancer l'application : `streamlit run scripts\app_rag.py`