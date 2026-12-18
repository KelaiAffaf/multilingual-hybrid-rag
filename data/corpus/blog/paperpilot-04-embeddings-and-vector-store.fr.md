---
title: "Construire PaperPilot 04 : des embeddings et un stockage vectoriel que vous comprenez"
summary: Transformer les passages en vecteurs normalisés avec bge-small, ajouter le préfixe de requête que beaucoup oublient, et construire un petit stockage vectoriel persistant avec filtre par article.
date: 2026-11-02
time: 09:30
series: Construire PaperPilot
part: 4
tags: RAG, Embeddings, Recherche vectorielle, Python
cover: /projects/paperpilot/architecture.fr.jpg
---

> Étape 4 de **Construire PaperPilot**. Précédente : [le découpage](/fr/blog/paperpilot-03-chunking).

## Le concept

Un **modèle d’embedding** transforme un texte en liste de nombres (ici 384) pour que les passages de sens proche se retrouvent proches. « Comment le modèle évite-t-il le surapprentissage ? » tombe près d’un passage sur le dropout et la régularisation, alors qu’ils n’ont presque aucun mot en commun. La recherche par mots-clés en est incapable. Voir [embedding](/fr/glossary/embedding).

La [similarité cosinus](/fr/glossary/cosine-similarity) mesure la proximité de deux vecteurs : 1,0 pour la même direction, 0 pour aucun rapport. Si vous **normalisez** les vecteurs (longueur 1), la similarité cosinus devient un simple produit scalaire, très rapide.

## Les détails qui comptent

- **Normaliser** chaque vecteur.
- Les modèles BGE sont entraînés avec un **préfixe de requête** : on l’ajoute aux questions, **pas** aux documents. L’oublier dégrade la recherche sans bruit.
- Stocker les métadonnées (article, titre, section, page) à côté de chaque vecteur : elles permettent le filtrage et les citations.
- Rendre les écritures **idempotentes** : indexer deux fois le même passage ne change rien.

## Des embeddings sans PyTorch

Nous utilisons le même modèle que le guide, `BAAI/bge-small-en-v1.5`, via **fastembed**, qui l’exécute avec ONNX. Sans PyTorch, toute l’application tient sur un serveur gratuit de 512 Mo.

```python
# paperpilot/embed.py
import numpy as np

QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
_model = None


def _normalize(m):
    return m / np.clip(np.linalg.norm(m, axis=1, keepdims=True), 1e-12, None)


def _fastembed():
    global _model
    if _model is None:            # chargement paresseux : le premier appel télécharge ~130 Mo, une fois
        from fastembed import TextEmbedding
        _model = TextEmbedding(settings.embed_model, cache_dir=settings.model_dir)
    return _model


def embed_docs(texts):
    vecs = np.array(list(_fastembed().embed(texts, batch_size=32)), dtype=np.float32)
    return _normalize(vecs)


def embed_query(q):
    return embed_docs([QUERY_PREFIX + q])[0]
```

Le vrai fichier contient aussi un minuscule encodeur « hash » utilisé seulement dans les tests, pour qu’ils ne téléchargent jamais de modèle.

## Un stockage vectoriel en 60 lignes

Pour quelques dizaines d’articles, une matrice NumPy suffit : une ligne par passage, sauvegardée sur disque. L’interface correspond à celle de ChromaDB, pour pouvoir changer plus tard. Une [base vectorielle](/fr/glossary/vector-database) devient intéressante à partir de centaines de milliers de passages.

```python
# paperpilot/store.py (extrait)
class PaperStore:
    def add_chunks(self, chunks):
        vecs = embed_docs([c.text for c in chunks])
        with self.lock:
            ids = {c["chunk_id"] for c in self.chunks}
            keep = [i for i, c in enumerate(chunks) if c.chunk_id not in ids]   # idempotent
            self.chunks += [asdict(chunks[i]) for i in keep]
            new = vecs[keep]
            self.vectors = new if self.vectors.size == 0 else np.vstack([self.vectors, new])
            self._save()

    def search(self, query, k=6, paper_ids=None):
        if not self.chunks:
            return []
        scores = self.vectors @ embed_query(query)        # similarité cosinus
        idx = [i for i in range(len(self.chunks))
               if not paper_ids or self.chunks[i]["paper_id"] in paper_ids]
        idx.sort(key=lambda i: -scores[i])
        return [self._hit(self.chunks[i], scores[i]) for i in idx[:k]]
```

`_hit` renvoie `{"id", "text", "meta": {paper_id, title, section, page}, "score"}`. Toute la suite utilise ce format. Voir [store.py](https://github.com/KelaiAffaf/codewithAfaf/blob/main/projects/paperpilot/paperpilot/store.py) pour `_save`, `_load`, `list_papers` et `delete_paper`.

> **Passer à l’échelle.** En entretien, on vous demandera « et avec un million de passages ? ». Réponse : une base vectorielle gérée (pgvector, Qdrant) avec un index approximatif (HNSW), des encodages par lots et des filtres par client. Même interface, autre `store.py`.

> **Point de contrôle 4.** Indexez deux articles, puis lancez `PaperStore().search("what dataset was used for evaluation?", k=3)`. Les trois passages doivent vraiment parler des données d’évaluation, avec des scores autour de 0,45 à 0,8. Ajoutez `paper_ids=[un_id]` et vérifiez que les résultats ne viennent que de cet article. Redémarrez Python et recherchez de nouveau : les résultats doivent persister.

### Ce que vous avez appris

- Les embeddings transforment le sens en géométrie ; la similarité cosinus mesure la proximité.
- Le préfixe BGE va sur les questions seulement.
- Un stockage simple avec filtre par métadonnées suffit pour commencer, et se remplace facilement.

**Pour aller plus loin :** embeddings et recherche vectorielle sont au cœur de [Build LLM Apps with RAG](/fr/courses/llm-apps-with-rag). Pour une explication sans jargon, voir [Mais comment marchent les embeddings ?](/fr/how-it-works/embeddings).

## Étape suivante

**Étape 5 : [recherche et réponses citées](/fr/blog/paperpilot-05-retrieval-and-cited-answers).** Nous récupérons les bonnes preuves, et obtenons des réponses qui les citent, ou qui disent honnêtement « introuvable ».
