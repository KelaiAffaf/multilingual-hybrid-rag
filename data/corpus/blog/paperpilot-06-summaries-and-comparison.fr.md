---
title: "Construire PaperPilot 06 : des résumés cités et des comparaisons équitables"
summary: Des résumés guidés par des questions au lieu de tout mettre dans le prompt, et une recherche par article pour qu’un long article ne domine pas la comparaison.
date: 2026-11-02
time: 09:50
series: Construire PaperPilot
part: 6
tags: RAG, Résumé, LLM, Python
cover: /projects/paperpilot/architecture.fr.jpg
---

> Étape 6 de **Construire PaperPilot**. Précédente : [recherche et réponses citées](/fr/blog/paperpilot-05-retrieval-and-cited-answers).

## Résumés : guidés par des questions, pas « tout dans le prompt »

Envoyer tout un article au modèle marche pour les courts, mais c’est cher, lent et impossible à citer. Nous posons plutôt **cinq questions fixes** (les facettes), récupérons les 4 meilleurs passages pour chacune, et répondons en 2 à 4 phrases. Chaque partie garde ses propres sources. Un dernier appel les fusionne en un TL;DR de 3 phrases.

```python
# paperpilot/prompts.py
FACETS = {
    "Problem and motivation": "What problem does the paper address and why does it matter?",
    "Method": "What is the proposed method or approach? Describe the key components.",
    "Data and experiments": "Which datasets, baselines and evaluation metrics were used?",
    "Key results": "What are the main quantitative results?",
    "Limitations": "What limitations or future work do the authors mention?",
}
```

L’alternative documentée est le **map-reduce** : résumer chaque passage, puis résumer les résumés. Meilleure couverture, coût plus élevé, citations plus faibles. Mentionnez les deux dans votre README.

```python
# paperpilot/service.py (extrait)
def summarize(self, paper_id):
    if paper_id in self._summaries:          # un résumé ne change jamais : on le met en cache
        return self._summaries[paper_id]

    def facet(item):
        name, question = item
        hits = self.store.search(question, k=4, paper_ids=[paper_id])
        user = f"CONTEXT:\n{format_context(hits)}\n\nQUESTION: {question}\nAnswer in 2-4 sentences."
        text = llm.complete(SYSTEM, user, max_tokens=500)
        _, invalid = parse_citations(text, hits)
        return {"name": name, "text": text, "sources": hits, "invalid_citations": invalid}

    with ThreadPoolExecutor(max_workers=3) as pool:   # plus rapide, sans brusquer les limites de débit
        sections = list(pool.map(facet, FACETS.items()))
    digest = "\n\n".join(f"{s['name']}: {s['text']}" for s in sections)
    tldr = llm.complete("Write a 3-sentence TL;DR of a research paper from these notes. "
                        "Do not include citation numbers.", digest, max_tokens=300)
    out = {"paper_id": paper_id, "tldr": tldr, "sections": sections}
    self._summaries[paper_id] = out
    return out
```

Deux améliorations par rapport à une version naïve : les 5 appels tournent **3 à la fois**, et les résumés sont **mis en cache**, car le résumé d’un article ne change jamais. Sur la démo publique, un résumé en cache ne coûte rien.

## Comparaison : chercher article par article, puis synthétiser

Si vous cherchez dans tous les articles à la fois, celui qui a le plus de texte correspondant domine et la comparaison est déséquilibrée. Pour chaque aspect, nous récupérons donc **k passages de chaque article séparément**, les fusionnons sans doublons, les numérotons, et demandons un tableau markdown avec les citations dans les cellules.

```python
def compare(self, paper_ids, aspects):
    found = {}
    for aspect in aspects:
        for pid in paper_ids:                 # recherche par article = comparaison équitable
            for h in self.store.search(aspect, k=3, paper_ids=[pid]):
                found[h["id"]] = h            # le dictionnaire supprime les doublons
    hits = list(found.values())
    titles = sorted({h["meta"]["title"] for h in hits})
    user = (f"CONTEXT:\n{format_context(hits)}\n\nPAPERS: {'; '.join(titles)}\n"
            f"ASPECTS: {', '.join(aspects)}\nProduce the comparison.")
    answer = llm.complete(COMPARE_SYSTEM, user, max_tokens=1800)
    _, invalid = parse_citations(answer, hits)
    return {"answer": answer, "sources": hits, "invalid_citations": invalid}
```

`COMPARE_SYSTEM` ajoute aux règles de base : une ligne par aspect, une colonne par article, « Not stated » quand les passages d’un article ne couvrent pas un aspect, puis 2 à 3 phrases sur les différences principales.

> **Point de contrôle 6.** `pp = PaperPilot(); pp.add_pdf(...)` pour deux articles, puis `pp.summarize(pid)` et `pp.compare([pid1, pid2], ["method", "datasets", "results"])`. Vérifiez **cinq affirmations** à la main dans les PDF. Si une affirmation est fausse, regardez le passage cité : a-t-il été mal récupéré, ou le modèle l’a-t-il mal lu ? Ce sont deux bugs différents, avec deux correctifs différents.

### Ce que vous avez appris

- Un résumé guidé par des questions reste cité et fonctionne sur de longs articles.
- La recherche par article rend les comparaisons équitables.
- Le cache et une concurrence limitée maîtrisent le coût et les limites de débit.

**Pour aller plus loin :** distinguer les bugs de recherche des bugs de génération est la compétence centrale de [Evals for LLM Apps](/fr/courses/evals-for-llm-apps).

## Étape suivante

**Étape 7 : [API, interface et robustesse](/fr/blog/paperpilot-07-api-ui-and-robustness).** Nous exposons le moteur en API REST et en interface web, et gérons tout ce qui peut mal tourner.
