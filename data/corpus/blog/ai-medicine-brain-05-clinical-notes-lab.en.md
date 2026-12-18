---
title: "AI, Medicine & the Brain 05: Hands-on, Extract Medications from Clinical Notes, Safely"
summary: A small Python lab. Synthetic notes, basic de-identification, an LLM with a strict schema, validation, and an eval that measures precision and recall. No real patient data, ever.
date: 2026-10-25
time: 14:00
series: AI, Medicine & the Brain
part: 5
tags: Clinical NLP, Medical AI, Evals, Python, Structured Output
cover: /blog/ai-medicine-brain-05-clinical-notes-lab/cover.jpg
---

> Part 5 of **AI, Medicine & the Brain**. [Part 4](/blog/ai-medicine-brain-04-risks-and-regulation) listed the risks. Now we build something small and measure it.
>
> This is a learning lab. Use synthetic data only. The output is not for diagnosis or treatment.

## The goal

Doctors write free text: "Started metformin 500 mg twice daily." Hospitals, researchers and pharmacists need structured data: `{name: metformin, dose: 500, unit: mg, frequency: twice daily}`.

We will build a pipeline that does this extraction with an LLM and, more important, **measures how often it is wrong**.

![Pipeline: synthetic note, de-identify, LLM with schema, validate, eval against gold labels, human review, plus four ground rules](/blog/ai-medicine-brain-05-clinical-notes-lab/pipeline.svg)

## Ground rules

1. **Never paste real patient records** into a demo, a notebook, or a cloud chatbot.
2. **Prefer a local model** for anything near health data. We use [Ollama](https://ollama.com) here.
3. **Log every input and output**, so you can audit mistakes.
4. **Not for diagnosis.** A human reviews every result before any use.

## Step 1: synthetic notes

[Synthetic data](/glossary/synthetic-data) looks like real data but describes no real person. [Synthea](https://synthetichealth.github.io/synthea/) generates synthetic patient records. For free-text notes, you can write a few by hand, which is what we do. Each note comes with its **gold labels**: the answers a careful human would extract.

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

The notes contain traps on purpose: a stopped drug (ibuprofen), an allergy (penicillin), a drug that was **not** given (amoxicillin), and a maximum dose that is not a prescription.

## Step 2: basic de-identification

[De-identification](/glossary/de-identification) removes details that point to a person. The US HIPAA "Safe Harbor" method lists 18 types of identifiers, such as names, dates, phone numbers and record numbers. Here is a toy version for our synthetic notes:

```python
import re

def deidentify(text: str) -> str:
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", "[DATE]", text)
    text = re.sub(r"\b\d{3}-\d{4}\b", "[PHONE]", text)
    text = re.sub(r"\bPt [A-Z][a-z]+ [A-Z][a-z]+", "Pt [NAME]", text)
    return text
```

Regexes miss a lot. For real projects, use a dedicated tool (for example Microsoft Presidio), add human checks, and follow your institution's rules.

## Step 3: the LLM with a strict schema

Never accept free text from the model. Define the shape you want and validate it.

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

# Ollama exposes an OpenAI-compatible API on your machine
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
MODEL = "qwen2.5:7b"  # any local model that follows JSON instructions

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
        print("LOG:", raw)                          # rule 3: log everything
        try:
            return Extraction.model_validate_json(raw)
        except ValidationError as err:
            print("Invalid output, retrying:", err.errors()[0]["msg"])
    return Extraction(medications=[])               # fail closed, never guess
```

Three choices matter here:

- [Temperature](/glossary/temperature) 0, for repeatable output.
- The prompt names the traps explicitly.
- If validation keeps failing, we return **nothing** rather than a guess. Failing closed is safer.

## Step 4: the eval

A demo that "looks right" proves nothing. We compare the model's output with the gold labels.

- **Precision:** of what the model extracted, how much is correct? Low precision means invented or wrong medications.
- **Recall:** of what it should have extracted, how much did it find? Low recall means missed medications.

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
        print("MISSED:", miss)
    for extra in pred - gold:
        print("EXTRA:", extra)

precision = tp / (tp + fp) if tp + fp else 0
recall = tp / (tp + fn) if tp + fn else 0
print(f"precision={precision:.2f} recall={recall:.2f}")
```

Read the `MISSED` and `EXTRA` lines, not only the scores. Typical errors: the stopped ibuprofen comes back, "1 g" becomes "1000 mg" (correct medically, wrong for exact matching, so decide whether to normalize units), or the two azithromycin doses merge into one.

In health, **a miss and an extra are not equal.** A missed anticoagulant can be more dangerous than an extra vitamin. Real projects weight errors by severity and look at each error type separately.

## Step 5: human review

The pipeline produces a draft. A qualified person checks it before anyone uses it. Design the review screen so the reviewer sees the source sentence next to each extracted item, and can correct it in one click. Corrections become new gold labels for your next eval.

## Going further

- Grow the test set to 50 notes, with more traps: abbreviations, negations, misspellings, French or Arabic notes.
- Compare two local models on the same set. Which has better recall?
- Add a check that each extracted drug name appears in the source text. This catches many [hallucinations](/glossary/hallucination).
- Learn the full method in [Evals for LLM Apps](/courses/evals-for-llm-apps).

### What you learned

- Use synthetic notes with gold labels, and include traps on purpose.
- De-identify, prefer a local model, and log every output.
- Force a schema, validate it, and fail closed.
- Measure precision and recall, and read every error.
- A human reviews before any use.

### Exercise

Add a fourth synthetic note with a negation ("no longer taking warfarin") and an abbreviation ("ASA 81 mg daily", which means aspirin). Run the eval. Did your prompt handle both?

## Next in the series

**Part 6: [learn like your brain](/blog/ai-medicine-brain-06-learn-like-your-brain).** We finish with neuroscience you can use today: how to study AI so it sticks.
