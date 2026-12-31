import json
import random
import re
from pathlib import Path
from collections import defaultdict
from langchain_ollama import OllamaLLM

BASE_DIR = Path(r"C:\Users\DELL\Documents\projet_ia")
CHUNKS_FILE = BASE_DIR / "processed" / "chunks.jsonl"
OUT_FILE = BASE_DIR / "processed" / "mon_profil.txt"

# Paramètres : tu peux augmenter NB_PAR_SOURCE si tu veux plus de détails
NB_PAR_SOURCE = 15       # 15 extraits par IA (~60 extraits au total)
TAILLE_LOT = 10          # Nombre d'extraits envoyés en une seule fois au modèle
MODEL_NAME = "llama3.2:latest"

def nettoyer_texte(texte: str) -> str:
    match = re.search(r'"content"\s*:\s*"(.*?)"(?:,|\})', texte, re.DOTALL)
    if match:
        texte = match.group(1)
    texte = texte.replace(r'\n', '\n').replace(r'\"', '"')
    texte = re.sub(r'\{.*?"type"\s*:\s*".*?"\s*,?', '', texte)
    texte = re.sub(r'"(id|parent_id|role|status|thinking_enabled|search_enabled|accumulated_token_usage|inserted_at)"\s*:\s*[^,}\]]+,?', '', texte)
    return texte.strip(' ,{}[]"')

print("Lecture des extraits depuis chunks.jsonl...")
par_source = defaultdict(list)

with open(CHUNKS_FILE, "r", encoding="utf-8") as f:
    for line in f:
        if not line.strip():
            continue
        item = json.loads(line)
        source = item.get("metadata", {}).get("source", "inconnu")
        txt = nettoyer_texte(item.get("text", ""))
        if len(txt) > 120:  # On garde uniquement les extraits consistants
            par_source[source].append(txt[:500])

# Sélection équilibrée d'extraits sur chaque plateforme
echantillon = []
for source, textes in par_source.items():
    nb = min(NB_PAR_SOURCE, len(textes))
    choisis = random.sample(textes, nb)
    for t in choisis:
        echantillon.append(f"[{source}] {t}")

random.shuffle(echantillon)
print(f"Échantillon sélectionné : {len(echantillon)} extraits répartis sur {list(par_source.keys())}")

llm = OllamaLLM(model=MODEL_NAME)

# Étape 1 : Résumer chaque lot séparément
mini_resumes = []
total_lots = (len(echantillon) + TAILLE_LOT - 1) // TAILLE_LOT

for i in range(0, len(echantillon), TAILLE_LOT):
    lot_num = (i // TAILLE_LOT) + 1
    lot = echantillon[i:i + TAILLE_LOT]
    bloc_texte = "\n\n---\n\n".join(lot)

    print(f"Analyse du lot {lot_num}/{total_lots} avec {MODEL_NAME}...")
    prompt_lot = f"""Voici des extraits de conversations d'un utilisateur avec différentes IA.
En français, décris en 4 ou 5 points concrets ce que ces extraits révèlent sur :
- ses sujets d'intérêt ou projets,
- sa façon de travailler ou de résoudre des problèmes,
- son style de communication (ton, langue, approche).
Ne mentionne que ce qui ressort vraiment des textes.

Extraits :
{bloc_texte}

Synthèse du lot :"""

    resume = llm.invoke(prompt_lot)
    mini_resumes.append(resume)

# Étape 2 : Fusionner tous les mini-résumés en un profil final
print("\nGénération du portrait final...")
tous_les_resumes = "\n\n".join(f"### Lot {idx}\n{r}" for idx, r in enumerate(mini_resumes, 1))

prompt_final = f"""Tu as analysé plusieurs lots d'extraits de conversations d'un même utilisateur.
À partir de ces notes, rédige un portrait clair, structuré et naturel en français (sans inventer d'informations).

Structure attendue :
1. **Personnalité & état d'esprit**
2. **Façon de travailler & approche technique**
3. **Projets & centres d'intérêt récurrents**
4. **Style de communication**

Notes d'analyse :
{tous_les_resumes}

Portrait final :"""

profil_final = llm.invoke(prompt_final)

OUT_FILE.write_text(profil_final, encoding="utf-8")

print("\n" + "=" * 50)
print(profil_final)
print("=" * 50)
print(f"\nTerminé ! Ton profil a été enregistré dans : {OUT_FILE}")