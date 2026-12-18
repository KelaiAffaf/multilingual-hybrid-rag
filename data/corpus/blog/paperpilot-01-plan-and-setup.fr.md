---
title: "Construire PaperPilot 01 : planifier le projet et préparer l’environnement"
summary: Ce que nous construisons, les deux pipelines derrière, les choix de conception à défendre en entretien, et une installation Python propre avec un seul fichier de configuration.
date: 2026-11-02
time: 09:00
series: Construire PaperPilot
part: 1
tags: RAG, Python, Projet, Installation
cover: /projects/paperpilot/architecture.fr.jpg
---

> **Construire PaperPilot** est un tutoriel en 9 étapes. Vous construisez un vrai assistant de recherche IA qui répond aux questions sur des articles **avec citations**, les résume et les compare. Essayez d’abord la [démo en ligne](/fr/projects/paperpilot), et gardez le [code complet](https://github.com/KelaiAffaf/codewithAfaf/tree/main/projects/paperpilot) ouvert dans un autre onglet.

## Ce que nous construisons

PaperPilot lit des articles de recherche en PDF et vous permet de :

- **Poser une question** et obtenir une réponse courte où chaque affirmation cite un passage, comme [2], avec l’article, la section et la page.
- **Résumer** un article : un TL;DR plus Problème, Méthode, Données, Résultats et Limites, chacun avec ses sources.
- **Comparer** 2 à 5 articles dans un tableau, avec les citations dans les cellules.

Un chatbot généraliste avec un PDF collé donne des réponses sans numéro de page, parfois inventées, et peine avec plusieurs articles. PaperPilot répond **uniquement à partir des articles sélectionnés**, vérifie ses propres citations dans le code, et dit « Je n’ai pas trouvé » au lieu de deviner.

## L’idée : le RAG en 60 secondes

Un [grand modèle de langage](/fr/glossary/llm) ne sait rien de *vos* PDF, et 50 articles ne tiendront jamais dans sa [fenêtre de contexte](/fr/glossary/context-window). La [génération augmentée par récupération (RAG)](/fr/glossary/rag) règle les deux problèmes en deux temps :

1. **Indexer une fois.** Découper chaque article en petits passages ([chunks](/fr/glossary/chunking)), transformer chaque passage en [embedding](/fr/glossary/embedding) (une liste de nombres qui capture son sens), et stocker les vecteurs dans une [base vectorielle](/fr/glossary/vector-database).
2. **Répondre souvent.** Transformer la question en vecteur, trouver les passages les plus proches, et ne donner *que ceux-là* au modèle, avec la consigne d’y répondre et de les citer.

![Les deux pipelines de PaperPilot : ingestion une fois par article, puis réponse à chaque question](/projects/paperpilot/architecture.fr.svg)

## Les choix de conception (à savoir défendre)

| Décision | Notre choix | Pourquoi |
|---|---|---|
| Framework | Python simple, sans LangChain | Vous comprenez et pouvez expliquer chaque étape |
| Passages | ~220 mots, chevauchement de 40, jamais à cheval sur deux sections | Une idée complète par passage ; le chevauchement garde les faits en bordure |
| Embeddings | `BAAI/bge-small-en-v1.5` via fastembed | Gratuit, tourne sur CPU, aucune donnée ne sort de votre machine, sans PyTorch |
| Stockage vectoriel | Une matrice NumPy sauvegardée sur disque | Suffisant pour des dizaines d’articles, zéro configuration, tient sur un serveur gratuit de 512 Mo |
| LLM | Gemini, offre gratuite par défaut | Remplaçable dans un seul fichier : Claude, OpenAI, Groq ou un modèle local via Ollama |
| Citations | Passages numérotés + vérification par regex | Peu coûteux, transparent, et testable |

> Le guide d’origine utilise ChromaDB et sentence-transformers. Nous gardons le même modèle et la même interface, mais avec fastembed et NumPy pour que la démo tienne sur un serveur gratuit. Revenir en arrière ne touche qu’un fichier à chaque fois.

## Préparer le projet (environ 20 minutes)

Il vous faut Python 3.11+, git, un éditeur de code et une clé Gemini gratuite depuis Google AI Studio.

```bash
mkdir paperpilot && cd paperpilot
git init
python3 -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
mkdir -p paperpilot tests eval data
touch paperpilot/__init__.py
```

`requirements.txt` :

```text
pymupdf>=1.24
fastembed>=0.4
numpy>=1.26
fastapi>=0.110
uvicorn>=0.29
python-multipart>=0.0.9
httpx>=0.27
python-dotenv>=1.0
rank-bm25>=0.2.2
```

```bash
pip install -r requirements.txt pytest streamlit
```

Créez `.env` (ne le commitez jamais) et ajoutez-le à `.gitignore` avec `.venv/`, `data/` et `__pycache__/` :

```text
LLM_PROVIDER=gemini
LLM_MODEL=gemini-3.1-flash-lite
GEMINI_API_KEY=votre-cle-ici
```

> **Ne commitez jamais votre clé d’API.** Commitez plutôt un `.env.example` avec des valeurs fictives. Si une clé arrive sur GitHub, révoquez-la immédiatement : supprimer le commit ne suffit pas.

## Un seul fichier de configuration

Tous les autres modules lisent leurs réglages ici : rien n’est codé en dur deux fois.

```python
# paperpilot/config.py
import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    llm_provider: str = os.getenv("LLM_PROVIDER", "gemini")
    llm_model: str = os.getenv("LLM_MODEL", "gemini-3.1-flash-lite")
    embedder: str = os.getenv("EMBEDDER", "fastembed")
    embed_model: str = os.getenv("EMBED_MODEL", "BAAI/bge-small-en-v1.5")
    data_dir: str = os.getenv("DATA_DIR", "data")
    top_k: int = int(os.getenv("TOP_K", "6"))
    chunk_words: int = int(os.getenv("CHUNK_WORDS", "220"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "40"))
    min_score: float = float(os.getenv("MIN_SCORE", "0.30"))

    @property
    def upload_dir(self) -> str:
        return os.path.join(self.data_dir, "papers")

    @property
    def index_dir(self) -> str:
        return os.path.join(self.data_dir, "index")


settings = Settings()
```

Le vrai fichier contient aussi les réglages de la démo (limites d’envoi, origines autorisées). Voir [config.py](https://github.com/KelaiAffaf/codewithAfaf/blob/main/projects/paperpilot/paperpilot/config.py).

## Où tout va vivre

```text
paperpilot/
  config.py     réglages
  ingest.py     PDF → paragraphes → passages      (étapes 2-3)
  embed.py      texte → vecteurs                  (étape 4)
  store.py      vecteurs + métadonnées, recherche (étape 4)
  prompts.py    prompts, contexte, citations      (étape 5)
  llm.py        le SEUL fichier qui appelle un modèle (étape 5)
  service.py    PaperPilot : ask / summarize / compare (étapes 5-6)
  hybrid.py     BM25 + vecteurs (étape 8, bonus)
api.py          API REST                          (étape 7)
streamlit_app.py interface web                    (étape 7)
eval/           jeu de référence + métriques      (étape 8)
tests/          pytest                            (étapes 2-9)
```

Le parsing, le stockage, les prompts et le client LLM sont séparés. Changer de modèle touche un seul fichier ; changer de base vectorielle aussi. C’est exactement ce que regardent les relecteurs.

> **Point de contrôle 1.** `python -c "from paperpilot.config import settings; print(settings)"` affiche vos réglages sans erreur.

### Ce que vous avez appris

- RAG = indexer une fois (découper, encoder, stocker), puis répondre souvent (récupérer, générer avec citations).
- Chaque choix de conception a une raison et une alternative que vous savez nommer.
- Un seul fichier de configuration et des modules séparés rendent le projet facile à faire évoluer.

**Pour aller plus loin :** la formation [Build LLM Apps with RAG](/fr/courses/llm-apps-with-rag) reprend le RAG depuis les bases, avec mentorat.

## Étape suivante

**Étape 2 : [parser les PDF en texte propre](/fr/blog/paperpilot-02-parse-pdfs).** Mauvaises données en entrée, mauvaises réponses en sortie : nous transformons des PDF à deux colonnes en paragraphes propres, étiquetés par section et par page.
