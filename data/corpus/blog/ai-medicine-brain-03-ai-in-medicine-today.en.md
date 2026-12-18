---
title: "AI, Medicine & the Brain 03: AI in Medicine Today, What Actually Works"
summary: Imaging, clinical notes, drug discovery, hospital operations and patient chat. Where medical AI has real evidence, where it is still promise, and the evidence ladder to judge any claim.
date: 2026-10-25
time: 12:00
series: AI, Medicine & the Brain
part: 3
tags: Medical AI, Healthcare, Imaging, Evidence, Clinical NLP
cover: /blog/ai-medicine-brain-03-ai-in-medicine-today/cover.jpg
---

> Part 3 of **AI, Medicine & the Brain**. After the brain ([Part 1](/blog/ai-medicine-brain-01-brain-inspired-networks), [Part 2](/blog/ai-medicine-brain-02-attention-and-memory)), we turn to the clinic.
>
> This post is education for builders. It is not medical advice.

## Headlines vs evidence

"AI beats doctors" makes a good headline. The useful question is different: **what was the evidence?** A model that scores well on exam questions has proven something very different from a model that helped real patients in a trial.

![Five areas where AI helps medicine, and the evidence ladder from benchmark to monitoring](/blog/ai-medicine-brain-03-ai-in-medicine-today/medicine.svg)

## The evidence ladder

Use this ladder for every medical AI claim you read.

1. **Benchmark.** The model answers exam questions or labels a public dataset. Cheap and fast. Says little about real care.
2. **Retrospective study.** The model runs on past patient data from a hospital. Better, but the data may not look like tomorrow's patients.
3. **Prospective study.** The model runs on new patients as they arrive, in real conditions.
4. **Randomized trial.** Patients or sites are randomly assigned to care with AI or without it, and outcomes are compared. The strongest evidence.
5. **Monitoring after launch.** Performance is tracked over time, because hospitals, devices and patients change.

Most medical AI papers stop at step 1 or 2. Few reach step 4.

## Area 1: imaging, the strongest evidence

Medical imaging is where AI is most mature. Images are digital, labeled by experts, and convolutional networks (Part 1) are very good at them.

- **Regulatory approvals.** The US FDA keeps a public list of AI-enabled medical devices. It passed **1,600 devices** in 2026, and most of them are in radiology.
- **First autonomous system.** In 2018, the FDA authorized IDx-DR (now LumineticsCore), the first AI system allowed to make a screening decision for diabetic eye disease without a specialist reading the image.
- **A randomized trial at scale.** The Swedish MASAI trial randomized more than 100,000 women in breast cancer screening. AI-supported screening detected **29% more cancers** (6.4 vs 5.0 per 1,000 women) with no increase in false positives, and cut the radiologists' screen-reading workload by **44%** (results published in The Lancet Digital Health, 2025).

That is step 4 of the ladder. This is what good evidence looks like.

## Area 2: clinical notes and documentation

Doctors spend a large part of their day writing notes. Two uses are growing fast:

- **Ambient scribes** listen to the consultation (with consent) and draft the note for the doctor to review.
- **[Clinical NLP](/glossary/clinical-nlp)** extracts structured data from free text: medications, doses, diagnoses, dates.

Early studies report less time spent on documentation and less burnout. The evidence is newer and mostly at steps 2 and 3. The risk is clear too: an LLM can write a fluent note containing a wrong dose. Part 5 builds a small extraction pipeline with evals for exactly this reason.

## Area 3: drug discovery

In 2024, Demis Hassabis and John Jumper shared the Nobel Prize in Chemistry for **AlphaFold**, which predicts a protein's 3D shape from its amino acid sequence, with David Baker for protein design. Shapes that took years in a lab now take minutes on a computer.

Keep the time scale in mind. A predicted structure is a starting point. A new medicine still needs years of lab work and clinical trials.

## Area 4: hospital operations

Less glamorous, often more useful: forecasting bed occupancy, scheduling, coding visits for billing, routing referrals. These tasks rarely touch a diagnosis, so the risk is lower and the value appears faster.

## Area 5: patient chat

Patients already ask chatbots about symptoms. Large models do well on medical exam questions: Google's Med-PaLM 2 reached about 86% on MedQA, a dataset of US licensing exam style questions, in 2023. But an exam score is step 1 of the ladder. Real patients describe symptoms vaguely, leave things out, and need someone to notice what they didn't say. Use here needs care, clear limits, and a path to a human.

## Three questions for any medical AI claim

1. **On which step of the ladder is the evidence?**
2. **Was it tested on patients like the ones it will serve?** Different country, hospital, device or population can change results.
3. **What happens when it is wrong?** A missed cancer and a wrong appointment slot are not the same risk.

### What you learned

- Judge medical AI by its evidence, from benchmark to randomized trial to monitoring.
- Imaging has the strongest evidence, including a randomized trial with 100,000+ women.
- Clinical notes and scribes are growing fast, with newer evidence and real risks.
- AlphaFold changed protein structure prediction, but drug development still takes years.
- A high exam score is not a clinical result.

### Exercise

Find one medical AI news story this week. Place its evidence on the ladder. Which of the three questions does the story answer, and which does it skip?

## Next in the series

**Part 4: [risks, bias and regulation](/blog/ai-medicine-brain-04-risks-and-regulation).** Why a model that works in one hospital fails in another, and what the FDA, the EU AI Act and the WHO expect.
