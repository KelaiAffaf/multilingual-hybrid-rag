---
title: "Construire PaperPilot 02 : transformer des PDF de recherche en texte propre et étiqueté"
summary: Mises en page à deux colonnes, mots coupés en fin de ligne et bibliographies ruinent la recherche. Nous produisons des paragraphes propres, étiquetés par section et page, et nous arrêtons avant les références.
date: 2026-11-02
time: 09:10
series: Construire PaperPilot
part: 2
tags: RAG, PDF, Python, Ingénierie des données
cover: /projects/paperpilot/chunking.fr.jpg
---

> Étape 2 de **Construire PaperPilot**. Précédente : [planifier et préparer](/fr/blog/paperpilot-01-plan-and-setup).

## Pourquoi cette étape compte plus qu’on ne le croit

Si le parsing est bâclé, aucune recherche astucieuse ne sauvera les réponses. Les articles de recherche sont difficiles : deux colonnes, en-têtes et pieds de page, mots coupés en fin de ligne, équations, et une bibliographie pleine de titres d’autres articles qui pollue les résultats.

Nous utilisons **PyMuPDF**, qui renvoie des *blocs* de texte avec leur position. Avec `sort=True`, les blocs arrivent dans l’ordre de lecture, ce qui règle la plupart des problèmes de deux colonnes.

## Ce que fait le code

1. Calcule une **empreinte du contenu** du fichier comme identifiant : envoyer deux fois le même PDF ne duplique jamais les données.
2. Devine le titre depuis les métadonnées du PDF, sinon depuis le premier bloc de texte assez long.
3. Lit les blocs de texte page par page, dans l’ordre de lecture.
4. **Nettoie** chaque bloc : recolle les mots coupés en fin de ligne, retire les retours à la ligne, réduit les espaces.
5. Détecte les titres comme Abstract, Introduction, Methods, Results, et garde la **section courante**.
6. **S’arrête aux références**, pour que la bibliographie ne soit jamais indexée.

```python
# paperpilot/ingest.py (partie 1)
import hashlib
import re
from pathlib import Path

import pymupdf

HEADING = re.compile(
    r"^\s*(\d+(\.\d+)*\.?\s+)?(abstract|introduction|related work|background|"
    r"methods?|methodology|approach|model architecture|experiments?|results|discussion|limitations|"
    r"conclusions?|references|bibliography)\s*$",
    re.I,
)
STOP_SECTIONS = {"References", "Bibliography"}


def file_id(path: str) -> str:
    return hashlib.sha1(Path(path).read_bytes()).hexdigest()[:12]


def clean(text: str) -> str:
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)  # recoller les mots coupés en fin de ligne
    text = re.sub(r"\s*\n\s*", " ", text)          # retours à la ligne → espaces
    return re.sub(r"\s{2,}", " ", text).strip()


def parse_pdf(path: str):
    """Renvoie (paper_id, title, [(texte_du_paragraphe, section, numero_de_page), ...])."""
    with pymupdf.open(path) as doc:
        pid, title = file_id(path), guess_title(doc, path)
        paragraphs, section, done = [], "Front Matter", False
        for pno, page in enumerate(doc, start=1):
            for blk in page.get_text("blocks", sort=True):
                txt, kind = blk[4], blk[6]
                if kind != 0:              # 0 = bloc de texte, 1 = bloc image
                    continue
                txt = clean(txt)
                m = HEADING.match(txt)
                if m:
                    section = m.group(3).title()
                    if section in STOP_SECTIONS:
                        done = True
                        break
                    continue
                if len(txt) >= 25:         # ignorer numéros de page et étiquettes isolées
                    paragraphs.append((txt, section, pno))
            if done:
                break
    return pid, title, paragraphs
```

`guess_title` est dans le [fichier complet](https://github.com/KelaiAffaf/codewithAfaf/blob/main/projects/paperpilot/paperpilot/ingest.py). Il ignore aussi le tampon latéral d’arXiv (« arXiv:1706.03762v7 … »), un détail qu’on ne découvre qu’en testant sur de vrais articles.

## Les limites connues (à dire en entretien)

- Les titres de section sont détectés par une regex : les titres inhabituels sont manqués.
- Le titre de l’article est une estimation.
- Les équations et tableaux sortent en texte désordonné.
- Un vrai mot composé coupé en fin de ligne (« state-of-\nthe-art ») est mal recollé.
- **Les PDF scannés n’ont aucune couche de texte.** L’étape 6 gère ce cas avec une erreur claire.

Écrivez-les dans votre README, avec « OCR et parsing tenant compte de la mise en page (GROBID, pymupdf4llm) » comme pistes futures. Connaître ses limites, c’est un signe de séniorité.

## Tester sans aucun PDF sur le disque

Nos tests créent à la volée un petit PDF avec des titres : ils tournent partout, y compris en CI.

```python
# tests/test_ingest.py (extrait)
def test_parse_real_pdf_sections_and_no_references(tmp_path):
    path = tmp_path / "paper.pdf"
    make_paper(str(path))                  # écrit un PDF de 2 pages avec des titres
    pid, title, paras = parse_pdf(str(path))
    sections = {s for _, s, _ in paras}
    assert {"Abstract", "Introduction", "Methods", "Results"} <= sections
    assert not any("cited paper about something" in t for t, _, _ in paras)
```

> **Point de contrôle 2.** Téléchargez 5 articles en accès libre sur arXiv (par exemple *Attention Is All You Need*, *BERT*, l’article sur le RAG, *LoRA*, *Lost in the Middle*). Lancez `pid, title, paras = parse_pdf("data/papers/votre-article.pdf")`, affichez le titre, les 5 premiers paragraphes et l’ensemble des sections. Les sections doivent être cohérentes, **sans texte de bibliographie**. Ajustez la regex jusqu’à ce que les 5 articles soient corrects.

### Ce que vous avez appris

- La qualité du parsing limite tout ce qui suit.
- Une empreinte du contenu rend l’ingestion idempotente.
- Garder la section et la page dès maintenant, c’est ce qui rend les citations possibles ensuite.

**Pour aller plus loin :** savoir lire logs et stack traces vous fera gagner des heures ici : voir [Les logs parlent](/fr/blog/learn-to-read-logs).

## Étape suivante

**Étape 3 : [le découpage](/fr/blog/paperpilot-03-chunking).** Nous découpons les paragraphes en passages adaptés à la recherche, sans perdre le sens.
