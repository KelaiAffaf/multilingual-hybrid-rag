---
title: "IA, médecine et cerveau 05 : pratique, extraire les médicaments de notes cliniques en sécurité"
summary: Un petit labo Python. Notes synthétiques, désidentification simple, un LLM avec un schéma strict, une validation, et une éval qui mesure précision et rappel. Jamais de vraies données patients.
date: 2026-10-25
time: 14:00
series: IA, médecine et cerveau
part: 5
tags: NLP clinique, IA médicale, Évals, Python, Sortie structurée
cover: /blog/ai-medicine-brain-05-clinical-notes-lab/cover.fr.jpg
---

> Partie 5 de **IA, médecine et cerveau**. La [partie 4](/fr/blog/ai-medicine-brain-04-risks-and-regulation) listait les risques. Construisons maintenant quelque chose de petit, et mesurons-le.
>
> C’est un labo d’apprentissage. Utilisez uniquement des données synthétiques. Les résultats ne servent ni au diagnostic ni au traitement.

## L’objectif

Les médecins écrivent en texte libre : « Started metformin 500 mg twice daily. » Les hôpitaux, les chercheurs et les pharmaciens ont besoin de données structurées : `{name: metformin, dose: 500, unit: mg, frequency: twice daily}`.

Nous allons construire un pipeline qui fait cette extraction avec un LLM et, surtout, qui **mesure à quelle fréquence il se trompe**. Les notes d’exemple sont en anglais, comme beaucoup de jeux de données cliniques. Le même code fonctionne avec des notes en français.

![Pipeline : note synthétique, désidentification, LLM avec schéma, validation, éval face à une référence, relecture humaine, plus quatre règles de base](/blog/ai-medicine-brain-05-clinical-notes-lab/pipeline.fr.svg)

## Les règles de base

1. **Ne collez jamais de vrais dossiers patients** dans une démo, un notebook ou un chatbot en ligne.
2. **Préférez un modèle local** pour tout ce qui touche aux données de santé. Nous utilisons ici [Ollama](https://ollama.com).
3. **Tracez chaque entrée et chaque sortie**, pour pouvoir auditer les erreurs.
4. **Pas pour diagnostiquer.** Un humain relit chaque résultat avant tout usage.

## Étape 1 : des notes synthétiques

Les [données synthétiques](/fr/glossary/synthetic-data) ressemblent à de vraies données mais ne décrivent personne de réel. [Synthea](https://synthetichealth.github.io/synthea/) génère des dossiers patients synthétiques. Pour des notes en texte libre, vous pouvez en écrire quelques-unes à la main, c’est ce que nous faisons. Chaque note est accompagnée de sa **référence** : les réponses qu’un humain attentif extrairait.

```python
NOTES = [
    {
        "text": "Pt John Doe, seen 2026-03-14. Started metformin 500 mg twice daily. "
                "Continue lisinopril 10 mg once daily. Call 555-0142 if dizzy.",
        "gold": [("metformin", 500, "mg"), ("lisinopril", 10, "mg")],
    },
    {
        "text": "Follow-up 2026-04-02. Stop ibuprofen. Paracetamol 1 g every 6 hours as needed, "
                "max 4 g/day. Vitamin D 1000 units daily.",
        "gold": [("paracetamol", 1, "g"), ("vitamin d", 1000, "units")],
    },
    {
        "text": "Allergy: penicillin. Amoxicillin NOT given. Started azithromycin 500 mg day 1, "
                "then 250 mg days 2 to 5.",
        "gold": [("azithromycin", 500, "mg"), ("azithromycin", 250, "mg")],
    },
]
```

Les notes contiennent des pièges volontaires : un médicament arrêté (ibuprofène), une allergie (pénicilline), un médicament **non** donné (amoxicilline), et une dose maximale qui n’est pas une prescription.

## Étape 2 : une désidentification simple

La [désidentification](/fr/glossary/de-identification) retire les détails qui permettent de reconnaître une personne. La méthode américaine HIPAA « Safe Harbor » liste 18 types d’identifiants, comme les noms, les dates, les numéros de téléphone et les numéros de dossier. Voici une version jouet pour nos notes synthétiques :

```python
import re

def deidentify(text: str) -> str:
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", "[DATE]", text)
    text = re.sub(r"\b\d{3}-\d{4}\b", "[PHONE]", text)
    text = re.sub(r"\bPt [A-Z][a-z]+ [A-Z][a-z]+", "Pt [NAME]", text)
    return text
```

Les regex ratent beaucoup de choses. Pour un vrai projet, utilisez un outil dédié (par exemple Microsoft Presidio), ajoutez des vérifications humaines, et suivez les règles de votre établissement.

## Étape 3 : le LLM avec un schéma strict

N’acceptez jamais du texte libre de la part du modèle. Définissez la forme attendue et validez-la.

```python
from typing import Literal, Optional
from pydantic import BaseModel, ValidationError
from openai import OpenAI

class Medication(BaseModel):
    name: str
    dose_value: Optional[float]
    dose_unit: Optional[Literal["mg", "g", "mcg", "mL", "units"]]
    frequency: Optional[str]

class Extraction(BaseModel):
    medications: list[Medication]

# Ollama expose une API compatible OpenAI sur votre machine
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
MODEL = "qwen2.5:7b"  # tout modèle local qui suit des consignes JSON

PROMPT = """Extract the medications the patient is currently prescribed or started.
Rules:
- Exclude stopped drugs, allergies, and drugs that were not given.
- A maximum daily dose is not a separate prescription.
- If a drug has several doses, return one item per dose.
Return JSON: {"medications": [{"name", "dose_value", "dose_unit", "frequency"}]}
Use lowercase generic names. Use null when a field is missing.

Note:
"""

def extract(note: str, retries: int = 2) -> Extraction:
    for _ in range(retries + 1):
        resp = client.chat.completions.create(
            model=MODEL,
            temperature=0,
            response_format={"type": "json_object"},
            messages=[{"role": "user", "content": PROMPT + note}],
        )
        raw = resp.choices[0].message.content
        print("LOG:", raw)                          # règle 3 : tout tracer
        try:
            return Extraction.model_validate_json(raw)
        except ValidationError as err:
            print("Sortie invalide, nouvel essai :", err.errors()[0]["msg"])
    return Extraction(medications=[])               # échouer fermé, ne jamais deviner
```

Trois choix comptent ici :

- Une [température](/fr/glossary/temperature) à 0, pour une sortie reproductible.
- Le prompt nomme explicitement les pièges.
- Si la validation échoue encore, on ne renvoie **rien** plutôt qu’une supposition. Échouer fermé est plus sûr.

## Étape 4 : l’éval

Une démo qui « a l’air juste » ne prouve rien. On compare la sortie du modèle à la référence.

- **Précision :** parmi ce que le modèle a extrait, quelle part est correcte ? Une précision faible signifie des médicaments inventés ou faux.
- **Rappel :** parmi ce qu’il aurait dû extraire, quelle part a-t-il trouvée ? Un rappel faible signifie des médicaments manqués.

```python
def to_set(meds):
    return {(m.name.lower(), m.dose_value, m.dose_unit) for m in meds}

tp = fp = fn = 0
for note in NOTES:
    pred = to_set(extract(deidentify(note["text"])).medications)
    gold = {(n, float(v), u) for n, v, u in note["gold"]}
    tp += len(pred & gold)
    fp += len(pred - gold)
    fn += len(gold - pred)
    for miss in gold - pred:
        print("MANQUÉ :", miss)
    for extra in pred - gold:
        print("EN TROP :", extra)

precision = tp / (tp + fp) if tp + fp else 0
recall = tp / (tp + fn) if tp + fn else 0
print(f"precision={precision:.2f} recall={recall:.2f}")
```

Lisez les lignes `MANQUÉ` et `EN TROP`, pas seulement les scores. Erreurs typiques : l’ibuprofène arrêté revient, « 1 g » devient « 1000 mg » (juste médicalement, faux pour une comparaison exacte, à vous de décider si vous normalisez les unités), ou les deux doses d’azithromycine fusionnent.

En santé, **un oubli et un ajout ne se valent pas.** Un anticoagulant manqué peut être plus dangereux qu’une vitamine en trop. Les vrais projets pondèrent les erreurs selon leur gravité et analysent chaque type d’erreur séparément.

## Étape 5 : la relecture humaine

Le pipeline produit un brouillon. Une personne qualifiée le vérifie avant tout usage. Concevez l’écran de relecture pour que la phrase source apparaisse à côté de chaque élément extrait, et que la correction se fasse en un clic. Les corrections deviennent de nouvelles références pour votre prochaine éval.

## Pour aller plus loin

- Agrandissez le jeu de test à 50 notes, avec plus de pièges : abréviations, négations, fautes de frappe, notes en français ou en arabe.
- Comparez deux modèles locaux sur le même jeu. Lequel a le meilleur rappel ?
- Ajoutez une vérification : chaque médicament extrait doit apparaître dans le texte source. Cela attrape beaucoup d’[hallucinations](/fr/glossary/hallucination).
- Apprenez la méthode complète dans [Evals for LLM Apps](/fr/courses/evals-for-llm-apps).

### Ce que vous avez appris

- Utilisez des notes synthétiques avec une référence, et ajoutez des pièges volontairement.
- Désidentifiez, préférez un modèle local, et tracez chaque sortie.
- Imposez un schéma, validez-le, et échouez fermé.
- Mesurez précision et rappel, et lisez chaque erreur.
- Un humain relit avant tout usage.

### Exercice

Ajoutez une quatrième note synthétique avec une négation (« no longer taking warfarin ») et une abréviation (« ASA 81 mg daily », c’est-à-dire de l’aspirine). Lancez l’éval. Votre prompt gère-t-il les deux cas ?

## Dans la suite de la série

**Partie 6 : [apprendre avec son cerveau](/fr/blog/ai-medicine-brain-06-learn-like-your-brain).** Nous terminons avec des neurosciences utiles dès aujourd’hui : comment étudier l’IA pour que ça reste.
