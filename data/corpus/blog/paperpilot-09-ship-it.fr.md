---
title: "Construire PaperPilot 09 : tests, CI, Docker, démo en ligne et un README qui fait embaucher"
summary: Des tests unitaires sans clé d’API, GitHub Actions, une image Docker, un déploiement gratuit sur Render avec limites, et le README, les lignes de CV et les réponses d’entretien qui présentent bien le projet.
date: 2026-11-02
time: 10:20
series: Construire PaperPilot
part: 9
tags: Tests, CI, Docker, Déploiement, Carrière
cover: /projects/paperpilot/architecture.fr.jpg
---

> Dernière étape de **Construire PaperPilot**. Précédente : [l’évaluation](/fr/blog/paperpilot-08-evaluation).

## Des tests sans clé d’API

Testez la logique pure : nettoyage, découpage, citations, stockage. Les appels LLM et les embeddings sont lents et non déterministes : on les teste via l’évaluation, et on les **simule** dans les tests unitaires. Notre `conftest.py` passe à un petit encodeur « hash », et les tests remplacent `llm.complete` par une fonction qui renvoie une réponse fixe.

```python
# tests/test_service.py (extrait)
def test_ask_cites_and_flags_invalid_citations(pp):          # le faux LLM répond "... [1]. Also see [9]."
    res = pp.ask("What dropout rate is applied to every sub-layer?")
    assert res["sources"] and res["invalid_citations"] == [9]


def test_summary_has_five_facets_and_is_cached(pp):
    s1 = pp.summarize(pp.a["paper_id"])
    n = len(pp.calls)
    s2 = pp.summarize(pp.a["paper_id"])
    assert len(s1["sections"]) == 5 and s1 is s2 and len(pp.calls) == n
```

Le dépôt contient 21 tests, dont le parcours complet de l’API avec un PDF généré et les limites de la démo. Lancez `pytest -q`.

## Intégration continue

```yaml
# .github/workflows/paperpilot.yml
name: paperpilot
on:
  push:
    paths: ["projects/paperpilot/**"]
jobs:
  test:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: projects/paperpilot
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt pytest
      - run: pytest -q
```

## Docker

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN python -c "from paperpilot.embed import embed_query; embed_query('warm up')"
EXPOSE 8000
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

Télécharger le modèle au moment du build rend la première question rapide. `docker compose up --build` lance le tout avec votre `.env`.

## Déployer une démo publique gratuitement

La démo de ce site tourne sur **l’offre gratuite de Render**, comme second service dans le même `render.yaml` que le site :

```yaml
  - type: web
    name: codewithafaf-paperpilot
    runtime: python
    plan: free
    rootDir: projects/paperpilot
    buildCommand: pip install -r requirements.txt && python -m paperpilot.build_demo
    startCommand: uvicorn api:app --host 0.0.0.0 --port $PORT
    healthCheckPath: /health
    envVars:
      - key: DEMO_MODE
        value: "true"
      - key: GEMINI_API_KEY
        sync: false          # à saisir dans le tableau de bord, jamais dans git
```

`build_demo` télécharge cinq articles arXiv en accès libre **au moment du build** (les PDF ne sont jamais commités) et les indexe. Avec `DEMO_MODE=true`, l’envoi est désactivé et les requêtes sont limitées. Les services gratuits s’endorment quand ils ne servent pas : la première requête après une pause prend environ une minute.

**Protégez votre portefeuille.** Une démo publique avec votre clé peut être abusée : gardez des limites d’envoi, des plafonds par utilisateur, et une limite de dépense ou une clé gratuite. N’indexez que des articles que vous avez le droit d’utiliser.

## Le présenter comme un pro

**Une structure de README qui marche :**

1. Titre, phrase d’accroche, GIF de démo (60 à 90 secondes : question, citation, comparaison).
2. Pourquoi il existe, en deux phrases.
3. Le schéma d’architecture et une courte explication.
4. Fonctionnalités et démarrage rapide en moins de 5 commandes.
5. **Le tableau d’évaluation avec vos vrais chiffres.**
6. Choix de conception et compromis.
7. Limites et pistes futures.
8. Technologies, structure, tests, licence.

**Lignes de CV** (remplacez [X] par vos chiffres mesurés) :

- Construit PaperPilot, un assistant de recherche RAG (Python, FastAPI, fastembed, React) qui répond aux questions avec des citations vérifiées, résume des articles et compare leurs résultats.
- Conçu un découpage par section et une recherche filtrée par article ; amélioré le hit@6 de [X] à [Y] grâce à la recherche hybride, mesuré sur un jeu de [N] questions.
- Mis en place la vérification des citations et une réponse de repli ; atteint [X] % de fidélité jugée par LLM et [Y] % de refus corrects.
- Livré une API REST documentée, une suite pytest, une CI et une démo publique gratuite avec limites anti-abus.

**Les questions qu’on vous posera :**

| Question | Une bonne réponse contient |
|---|---|
| Pourquoi le RAG plutôt que le [fine-tuning](/fr/glossary/fine-tuning) ? | Les connaissances changent ; citations et vérifiabilité ; pas de coût d’entraînement. Le fine-tuning apprend un style, pas des faits |
| Comment avez-vous choisi la taille des passages ? | Votre tableau d’expériences, et le compromis précision-contexte |
| Comment évitez-vous les hallucinations ? | On les réduit et on les détecte : prompt ancré, seuil, repli, vérification des citations, éval de fidélité |
| La recherche renvoie de mauvais résultats. Déboguez. | Séparer recherche et génération ; inspecter les passages ; puis parsing, découpage, reformulation, hybride, reranking |
| Et avec des millions de passages ? | Base vectorielle gérée avec HNSW, ingestion asynchrone, encodage par lots, cache, filtres par client |
| Quels sont les risques de sécurité ? | Injection de prompt via les PDF, données personnelles dans les envois, fuite de clé, abus par le coût, et vos parades |

## La checklist finale

- [ ] Le parsing est correct sur 5 articles ; références exclues
- [ ] Les passages respectent les sections ; le chevauchement fonctionne
- [ ] Filtre par article, seuil et reformulation des suivis fonctionnent
- [ ] Citations affichées, citations invalides signalées, « introuvable » vérifié
- [ ] Cinq affirmations de résumé et de comparaison vérifiées à la main
- [ ] API et interface marchent de bout en bout, avec des erreurs lisibles
- [ ] Jeu de référence, ligne de référence, deux expériences avec conclusions
- [ ] Les tests passent en local et en CI ; Docker tourne depuis un clone propre
- [ ] Aucun secret ni PDF dans git ; limites sur la démo publique
- [ ] README avec démo, schéma, tableau de résultats et limites

### Ce que vous avez appris

- Les tests simulent les parties lentes et aléatoires et fixent la logique.
- Une démo publique gratuite a besoin de limites et de données préparées au build.
- La présentation, les chiffres et des limites honnêtes rendent un projet convaincant.

**Continuer à construire :** [Build LLM Apps with RAG](/fr/courses/llm-apps-with-rag), [Evals for LLM Apps](/fr/courses/evals-for-llm-apps) et [AI Security for Builders](/fr/courses/ai-security-for-builders). Retour à la [page du projet PaperPilot](/fr/projects/paperpilot).
