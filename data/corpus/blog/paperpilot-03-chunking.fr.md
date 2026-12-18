---
title: "Construire PaperPilot 03 : un découpage qui respecte les sections"
summary: Trop grand et la recherche devient floue, trop petit et le passage perd son contexte. Nous regroupons les paragraphes en passages d’environ 220 mots avec 40 mots de chevauchement, sans jamais franchir une section.
date: 2026-11-02
time: 09:20
series: Construire PaperPilot
part: 3
tags: RAG, Découpage, Python
cover: /projects/paperpilot/chunking.fr.jpg
---

> Étape 3 de **Construire PaperPilot**. Précédente : [parser les PDF](/fr/blog/paperpilot-02-parse-pdfs).

## Le concept

Un [embedding](/fr/glossary/embedding) représente un passage par un seul vecteur. Un passage trop grand mélange plusieurs idées et la recherche devient floue. Un passage trop petit perd le contexte nécessaire. Les articles de recherche se comportent bien autour de **150 à 300 mots**.

Nous ajoutons aussi un **chevauchement de 40 mots** entre passages voisins : une phrase à cheval sur une frontière reste entière dans au moins un passage. C’est le [découpage (chunking)](/fr/glossary/chunking), l’un des réglages qui influencent le plus la qualité.

![Découpage par section : références ignorées, chevauchement seulement à l’intérieur d’une section](/projects/paperpilot/chunking.fr.svg)

## Les règles de notre découpeur

- **Ne jamais franchir une section.** Un passage de Methods ne doit pas contenir la moitié de Results.
- Regrouper des paragraphes entiers jusqu’au budget de mots ; ne couper que les paragraphes plus longs que ce budget.
- Reporter un chevauchement dans le passage suivant *à l’intérieur* d’une section, jamais entre sections.
- Noter la **page** où commence chaque passage et sa **section** : elles alimentent les citations.
- Éliminer les petits restes (moins de 30 mots) qui n’ont pas de sens seuls.

```python
# paperpilot/ingest.py (partie 2)
@dataclass
class Chunk:
    chunk_id: str
    paper_id: str
    title: str
    section: str
    page: int
    text: str


def chunk(paragraphs, pid, title, target=None, overlap=None) -> list[Chunk]:
    target = target or settings.chunk_words
    overlap = settings.chunk_overlap if overlap is None else overlap
    chunks, buf = [], []
    new, page, section = 0, None, None

    def flush(keep_tail=True):
        nonlocal buf, new, page
        if new > 0 and len(buf) >= 30:   # 'new' évite un passage fait uniquement de chevauchement
            chunks.append(Chunk(f"{pid}-{len(chunks)}", pid, title, section, page, " ".join(buf)))
        buf = buf[-overlap:] if keep_tail and overlap else []
        new, page = 0, None

    for txt, sec, pno in paragraphs:
        if sec != section:                # nouvelle section : fermer le passage, sans chevauchement
            flush(keep_tail=False)
            section = sec
        words = txt.split()
        for i in range(0, len(words), target):
            piece = words[i : i + target]
            if buf and len(buf) + len(piece) > target:
                flush()
            if page is None:
                page = pno
            buf.extend(piece)
            new += len(piece)
    flush(keep_tail=False)
    return chunks


def ingest_pdf(path: str) -> list[Chunk]:
    pid, title, paragraphs = parse_pdf(path)
    return chunk(paragraphs, pid, title)
```

Pourquoi le compteur `new` ? Sans lui, après un `flush`, le tampon contient encore les 40 mots de chevauchement, et le dernier `flush` pourrait produire un « passage » composé uniquement de texte déjà indexé.

## Des tests qui fixent le comportement

```python
def test_chunks_never_cross_sections_and_respect_budget():
    paras = [("word " * 300, "Introduction", 1), ("word " * 100, "Methods", 2)]
    chunks = chunk(paras, "p1", "Title", target=220, overlap=40)
    assert {c.section for c in chunks} == {"Introduction", "Methods"}
    assert all(len(c.text.split()) <= 300 for c in chunks)


def test_overlap_is_carried_within_a_section():
    words = [f"w{i}" for i in range(400)]
    out = chunk([(" ".join(words), "Methods", 1)], "p", "T", target=200, overlap=40)
    assert out[1].text.split()[:40] == out[0].text.split()[-40:]
```

> **Point de contrôle 3.** Découpez un vrai article et affichez le nombre de passages (souvent 40 à 120 pour un article de conférence), la moyenne de mots par passage (proche de 200) et trois passages au hasard. Lisez-les : chacun doit avoir du sens seul. S’ils s’arrêtent au milieu d’une idée, revoyez la gestion des paragraphes.

### Ce que vous avez appris

- La taille des passages est un compromis entre précision et contexte. Vous la mesurerez à l’étape 8.
- Le chevauchement protège les faits situés sur une frontière.
- Section et page sont stockées maintenant, pour les citations plus tard.

**Pour aller plus loin :** les stratégies de découpage, dont le découpage sémantique, sont traitées dans [Build LLM Apps with RAG](/fr/courses/llm-apps-with-rag).

## Étape suivante

**Étape 4 : [embeddings et stockage vectoriel](/fr/blog/paperpilot-04-embeddings-and-vector-store).** Nous rendons les passages cherchables par le sens.
