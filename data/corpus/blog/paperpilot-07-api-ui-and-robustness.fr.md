---
title: "Construire PaperPilot 07 : API REST, interface web, et tout ce qui peut mal tourner"
summary: Une couche FastAPI légère avec documentation sur /docs, une interface Streamlit avec les sources sous chaque réponse, et les parties ennuyeuses qui séparent une démo d’un logiciel : limites, erreurs lisibles, réessais, secrets.
date: 2026-11-02
time: 10:00
series: Construire PaperPilot
part: 7
tags: FastAPI, Streamlit, Python, Production
cover: /projects/paperpilot/architecture.fr.jpg
---

> Étape 7 de **Construire PaperPilot**. Précédente : [résumés et comparaisons](/fr/blog/paperpilot-06-summaries-and-comparison).

## D’abord, la robustesse

| Risque | Ce que nous faisons |
|---|---|
| PDF scannés ou vides | `add_pdf` lève « No extractable text found. Is this a scanned PDF? » ; l’interface et l’API l’affichent comme un message clair |
| Fichiers énormes | Taille limitée (25 Mo), erreur 413 claire |
| Erreurs LLM, limites de débit | Réessai avec délai croissant dans `llm.py` ; l’API renvoie une erreur 503 lisible, jamais une stack trace |
| Envois en double | Empreinte du contenu comme identifiant, déjà fait à l’étape 2 |
| Citations inventées | `invalid_citations` renvoyé avec chaque réponse ; l’interface affiche un avertissement |
| Injection de prompt dans les PDF | Les passages sont des données, pas des instructions : règle 6 du prompt système, et les consignes restent dans le rôle système |
| Secrets | Clés uniquement en variables d’environnement ; ne jamais journaliser des prompts complets contenant les documents |
| Abus de la démo publique | Envoi désactivé, limites par IP et par jour (ci-dessous) |

## L’API REST

Toute la logique vit dans `PaperPilot`, l’API reste donc légère. FastAPI génère une documentation interactive sur `/docs`.

```python
# api.py (extrait)
app = FastAPI(title="PaperPilot API", version="1.0")
pp = PaperPilot()


class AskIn(BaseModel):
    question: str = Field(min_length=3, max_length=500)
    paper_ids: list[str] | None = None
    history: list[tuple[str, str]] = Field(default_factory=list, max_length=12)


@app.post("/ask")
def ask(body: AskIn, request: Request):
    spend(request, 2 if body.history else 1)     # limites de la démo ; un suivi coûte un appel de plus
    return llm_call(pp.ask, body.question, body.paper_ids, body.history)


@app.get("/papers/{paper_id}/summary")
def summary(paper_id: str, request: Request):
    if not pp.store.has_paper(paper_id):
        raise HTTPException(404, "Unknown paper.")
    if paper_id not in pp._summaries:            # les résumés en cache sont gratuits
        spend(request, 1)
    return llm_call(pp.summarize, paper_id)
```

`llm_call` transforme une `LLMError` en erreur 503 avec un message lisible. `spend` applique les limites de la démo seulement si `DEMO_MODE=true` : 15 requêtes par heure et par IP, 300 par jour au total, pour qu’une clé gratuite ne soit pas vidée. Fichier complet : [api.py](https://github.com/KelaiAffaf/codewithAfaf/blob/main/projects/paperpilot/api.py).

```bash
uvicorn api:app --reload
# ouvrir http://127.0.0.1:8000/docs
curl -F "file=@data/papers/attention.pdf" http://127.0.0.1:8000/papers
curl -X POST http://127.0.0.1:8000/ask -H "Content-Type: application/json" \
     -d '{"question": "What optimizer and learning-rate schedule were used?"}'
```

> **Point de contrôle 7a.** Ouvrez `/docs`, envoyez un PDF, listez les articles, posez une question et comparez deux articles, le tout depuis le navigateur. Mettez une capture de cette page dans votre README.

## L’interface web

Streamlit relance votre script de haut en bas à chaque interaction : gardez l’objet coûteux derrière `@st.cache_resource` et la conversation dans `st.session_state`.

```python
# streamlit_app.py (extrait)
@st.cache_resource
def get_app() -> PaperPilot:
    return PaperPilot()


def show_sources(hits, invalid=()):
    if invalid:
        st.warning(f"The model cited passage(s) {list(invalid)} that were not retrieved. Verify manually.")
    for i, h in enumerate(hits, 1):
        m = h["meta"]
        with st.expander(f"[{i}] {m['title'][:48]} | {m['section']} | p.{m['page']} | score {h['score']:.2f}"):
            st.write(h["text"])
```

La barre latérale contient la bibliothèque (envoi + choix des articles à interroger), avec trois onglets : **Ask**, **Summarize**, **Compare**. Fichier complet : [streamlit_app.py](https://github.com/KelaiAffaf/codewithAfaf/blob/main/projects/paperpilot/streamlit_app.py). La [démo en ligne](/fr/projects/paperpilot) de ce site utilise la même API avec une interface React.

```bash
streamlit run streamlit_app.py
```

> **Point de contrôle 7b.** Envoyez deux PDF, posez une question, puis une question de suivi avec « it » ou « that method », générez un résumé, lancez une comparaison. Ensuite, essayez de tout casser : un PDF scanné, une question hors sujet, aucun article sélectionné. Corrigez ce qui plante. Enregistrez une capture vidéo de 60 à 90 secondes : ce sera votre démo.

### Ce que vous avez appris

- Une API légère au-dessus d’une seule classe de service garde l’interface et l’API cohérentes.
- Des erreurs lisibles, des limites et des réessais font partie du produit.
- Une démo publique doit protéger votre budget d’API.

**Pour aller plus loin :** lire les logs et stack traces quand l’interface échoue : [Les logs parlent](/fr/blog/learn-to-read-logs). Déployer et faire tourner des services : [MLOps: Ship Models to Production](/fr/courses/mlops-ship-models-to-production).

## Étape suivante

**Étape 8 : [l’évaluation](/fr/blog/paperpilot-08-evaluation).** Nous remplaçons « ça a l’air de marcher » par des chiffres.
