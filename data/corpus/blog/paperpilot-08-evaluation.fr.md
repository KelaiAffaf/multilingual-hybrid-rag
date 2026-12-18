---
title: "Construire PaperPilot 08 : évaluer la recherche et les réponses, puis améliorer avec des preuves"
summary: Un jeu de questions de référence, hit@k et MRR pour la recherche, fidélité jugée par un LLM et refus corrects pour les réponses, puis recherche hybride et reranking mesurés un changement à la fois.
date: 2026-11-02
time: 10:10
series: Construire PaperPilot
part: 8
tags: Évals, RAG, Recherche, Python
cover: /projects/paperpilot/evaluation.fr.jpg
---

> Étape 8 de **Construire PaperPilot**. Précédente : [API, interface et robustesse](/fr/blog/paperpilot-07-api-ui-and-robustness).

C’est l’étape qui impressionne le plus les ingénieurs seniors. Les [évals](/fr/glossary/evals) transforment « ça a l’air de marcher » en chiffres que l’on peut améliorer.

![Mesurer séparément la recherche et les réponses, puis expérimenter un changement à la fois](/projects/paperpilot/evaluation.fr.svg)

Deux questions demandent des réponses séparées, car elles échouent pour des raisons différentes :

- **Qualité de la recherche :** le bon passage est-il revenu ? Métriques : **hit@k** (un passage pertinent dans le top k ?) et **MRR** (rang réciproque moyen : récompense un bon passage classé haut).
- **Qualité des réponses :** la réponse est-elle **fidèle** au texte récupéré (aucune affirmation sans appui), et le système dit-il bien « introuvable » quand l’article ne répond pas ?

## 1. Construire un jeu de référence (30 à 50 questions)

Choisissez 5 articles. Pour chacun, écrivez 6 à 10 questions auxquelles l’article répond, et copiez une ou deux **expressions distinctives** du passage qui répond (la « preuve »). Ajoutez 5 à 10 questions **sans réponse**, comme « Sur quel GPU l’ont-ils entraîné ? » quand l’article ne le dit jamais. Récupérez les identifiants avec `GET /papers`.

```text
{"question": "Which optimizer was used?", "paper_id": "a1b2c3d4e5f6", "evidence": ["Adam"], "answerable": true}
{"question": "Which dataset?", "paper_id": "a1b2c3d4e5f6", "evidence": ["WMT 2014"], "answerable": true}
{"question": "How many A100 GPUs?", "paper_id": "a1b2c3d4e5f6", "evidence": [], "answerable": false}
```

## 2. Mesurer

```python
# eval/run_eval.py (extrait)
def retrieval_eval(k=None, hybrid=False):
    k, store = k or settings.top_k, PaperStore()
    rows = [e for e in load() if e["answerable"]]
    hits_k, rr = 0, 0.0
    for ex in rows:
        hits = retrieve(store, ex, k, hybrid)
        rank = next((i for i, h in enumerate(hits, 1)
                     if any(p.lower() in h["text"].lower() for p in ex["evidence"])), None)
        if rank:
            hits_k += 1
            rr += 1 / rank
    print(f"retrieval  n={len(rows)}  hit@{k}={hits_k / len(rows):.2f}  MRR={rr / len(rows):.2f}")
```

Pour les réponses, un second appel au modèle joue le rôle de vérificateur strict (un « juge LLM ») et renvoie `{"supported": true|false}`. Les questions sans réponse ne passent que si la réponse contient exactement la phrase de repli. Voir [run_eval.py](https://github.com/KelaiAffaf/codewithAfaf/blob/main/projects/paperpilot/eval/run_eval.py).

```bash
python -m eval.run_eval --retrieval        # gratuit : aucun appel LLM
python -m eval.run_eval                    # ajoute fidélité et refus
```

## 3. Expérimenter, un changement à la fois

Gardez dans votre README un tableau de résultats avec **vos propres chiffres mesurés** :

| Expérience | hit@6 | MRR | Fidélité | Latence | Conclusion |
|---|---|---|---|---|---|
| Référence (220 mots, bge-small) | | | | | |
| Passages de 120 / 400 mots | | | | | |
| Chevauchement 0 / 40 / 80 | | | | | |
| k = 3 / 6 / 10 | | | | | |
| + Hybride BM25 + vecteurs | | | | | |
| + Reranking cross-encoder | | | | | |

## Amélioration 1 : la recherche hybride

La recherche vectorielle excelle sur le sens mais peut rater des mots exacts : noms de modèles, de jeux de données, acronymes. **BM25** est un classement par mots-clés classique qui les trouve. La [recherche hybride](/fr/glossary/hybrid-search) fusionne les deux classements avec la **Reciprocal Rank Fusion** : chaque résultat gagne 1 / (60 + rang) dans chaque liste où il apparaît.

```python
# paperpilot/hybrid.py
def rrf(rank_lists, k=60):
    scores = {}
    for ranks in rank_lists:
        for pos, doc_id in enumerate(ranks, 1):
            scores[doc_id] = scores.get(doc_id, 0) + 1 / (k + pos)
    return sorted(scores, key=scores.get, reverse=True)


def hybrid_search(store, query, paper_ids=None, k=6):
    docs = store.get_chunks(paper_ids)
    bm25 = BM25Okapi([d["text"].lower().split() for d in docs])
    sc = bm25.get_scores(query.lower().split())
    bm_rank = [docs[i]["id"] for i in sorted(range(len(docs)), key=lambda i: -sc[i])[:20]]
    vec_hits = store.search(query, k=20, paper_ids=paper_ids)
    by_id = {d["id"]: d for d in docs} | {h["id"]: h for h in vec_hits}
    return [by_id[i] for i in rrf([bm_rank, [h["id"] for h in vec_hits]])[:k]]
```

Lancez `python -m eval.run_eval --retrieval --hybrid` et comparez avec la référence.

## Amélioration 2 : le reranking

La recherche par embeddings compare la question et un passage *séparément*. Un **cross-encoder** les lit *ensemble* et note la pertinence bien plus précisément, mais lentement : on l’utilise sur une présélection, on récupère 20 passages, on les reclasse, on garde les 5 meilleurs. Voir [reranking](/fr/glossary/reranking). Il demande un modèle plus lourd, donc nous le laissons hors de la démo gratuite et le documentons comme prochaine amélioration.

## Soyez honnête sur les limites

Un jeu de 40 questions écrites par vous est petit et peut favoriser des formulations faciles. Dites-le dans le README, avec ce que vous feriez pour l’améliorer : plus d’articles, des questions écrites par quelqu’un d’autre, des questions piégées. Un juge LLM est imparfait aussi : vérifiez 10 de ses verdicts à la main.

> **Point de contrôle 8.** Vous avez un jeu de référence, une ligne de référence, et au moins deux expériences avec une conclusion écrite, comme « des passages de 400 mots ont fait baisser le MRR car ils mélangeaient des sujets sans rapport ».

### Ce que vous avez appris

- Évaluer séparément la recherche et la génération.
- hit@k et MRR sont gratuits à calculer et attrapent la plupart des problèmes.
- Améliorer une chose à la fois, et garder les chiffres.

**Pour aller plus loin :** toute la méthode, avec juges, tests de non-régression et tableaux de bord, c’est [Evals for LLM Apps](/fr/courses/evals-for-llm-apps).

## Étape suivante

**Étape 9 : [tests, CI, Docker et déploiement](/fr/blog/paperpilot-09-ship-it).** N’importe qui peut cloner, lancer et faire confiance à votre projet, et le voir en ligne.
