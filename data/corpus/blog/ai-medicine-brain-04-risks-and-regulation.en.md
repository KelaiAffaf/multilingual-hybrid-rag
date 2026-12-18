---
title: "AI, Medicine & the Brain 04: Risks, Bias and Regulation of Medical AI"
summary: Biased data, wrong proxies, data shift, hallucinations and automation bias. Two real cases, five safeguards, and what the FDA, the EU AI Act and the WHO expect from medical AI.
date: 2026-10-25
time: 13:00
series: AI, Medicine & the Brain
part: 4
tags: Medical AI, Bias, Regulation, EU AI Act, Safety
cover: /blog/ai-medicine-brain-04-risks-and-regulation/cover.jpg
---

> Part 4 of **AI, Medicine & the Brain**. [Part 3](/blog/ai-medicine-brain-03-ai-in-medicine-today) showed where medical AI works. Now: how it fails, and the rules around it.
>
> This post is education for builders. It is not medical or legal advice.

## Most failures don't come from the model

When medical AI fails, the cause is rarely a bug in the network. It is usually the **data** the model learned from, the **target** it was told to predict, or the **way people use it**.

![Five risks, five safeguards, and three regulatory frameworks for medical AI](/blog/ai-medicine-brain-04-risks-and-regulation/risks.svg)

## Five risks

**1. Biased data.** If some groups are missing or rare in the training data, the model works worse for them. Skin lesion datasets with few dark-skin images are a well-known example.

**2. The wrong proxy.** In 2019, Obermeyer and colleagues published in *Science* a study of an algorithm used across US hospitals to decide which patients get extra care. It predicted **health costs** as a stand-in for **health needs**. Because less money had historically been spent on Black patients with the same level of illness, the algorithm ranked them as healthier than they were. The authors estimated that fixing the target would raise the share of Black patients flagged for extra help from 17.7% to 46.5%. The model predicted its target well. The target was wrong.

**3. [Data shift](/glossary/data-shift).** A model trained in one hospital meets new devices, new populations and new habits in another. In 2021, an external validation of a widely used sepsis prediction model, published in *JAMA Internal Medicine*, found it performed far worse than its developer reported and missed about two thirds of sepsis cases, while raising many alerts. The pandemic also shifted patient data overnight.

**4. Hallucination.** LLMs write fluent, confident text. In a clinical summary, a [hallucination](/glossary/hallucination) looks exactly like a fact: a dose, an allergy, a test that never happened.

**5. [Automation bias](/glossary/automation-bias).** People trust a machine's answer and stop checking, even when their own judgment was right. A good model with a careless workflow can do harm.

## Five safeguards

1. **Evaluate per subgroup.** Report performance by age, sex, ethnicity, site and device, never only the average. An average can hide who gets hurt.
2. **Validate externally.** Test on data from another hospital and another time period before you trust a number. This is [external validation](/glossary/external-validation).
3. **Keep a human in charge.** Design the workflow so a clinician decides, and make it easy to disagree with the model.
4. **Monitor after launch.** Track performance and alert rates over time. Data shift is not a one-time event.
5. **Privacy by design.** Use the least data you need. [De-identify](/glossary/de-identification) it. Prefer [synthetic data](/glossary/synthetic-data) for development and demos.

These map directly to [evals](/glossary/evals) and [guardrails](/glossary/guardrails), the same discipline I teach in [Evals for LLM Apps](/courses/evals-for-llm-apps).

## The rules

Regulation differs by country, and it changes. Here is the big picture as of October 2026. Always check the current official text for your case.

**United States: the FDA.** Software that diagnoses or treats can be a medical device ("software as a medical device"). The FDA publishes a list of AI-enabled devices it has authorized, more than **1,600** in 2026. It has also issued guidance on how manufacturers can plan model updates in advance.

**European Union: the AI Act and medical device rules.** AI that is part of a regulated medical device counts as **high-risk** under the EU AI Act. High-risk systems need risk management, data governance, documentation, human oversight, and accuracy and robustness testing. In 2026, the EU adopted a "Digital Omnibus" amendment that moved the dates: obligations for high-risk systems listed in Annex III apply from **2 December 2027**, and for AI in products such as medical devices from **2 August 2028**. Medical devices also remain under the existing Medical Device Regulation. Health data is a special category under the GDPR.

**Global: the WHO.** The World Health Organization published guidance on the ethics and governance of AI for health in 2021, and specific guidance on large multimodal models (including LLMs) in 2024. It asks for transparency, accountability, human oversight, and attention to equity.

**Elsewhere.** Many countries, including in Africa and the Middle East, are writing their own AI and health data rules, often using the WHO and EU texts as a reference. If you build for a specific country, read its health data law first.

## A builder's checklist

- [ ] Is the target the real outcome, or a proxy?
- [ ] Do I report results per subgroup?
- [ ] Did I test on data from another site and another time?
- [ ] Who decides, and how do they override the model?
- [ ] What do I monitor after launch?
- [ ] Do I use the least data possible, de-identified or synthetic?
- [ ] Which regulation applies, and when?

### What you learned

- Most medical AI failures come from data, targets and workflows.
- The Obermeyer study shows how a wrong proxy creates bias.
- Data shift and automation bias can break a model that looked good on paper.
- Safeguards: subgroup evals, external validation, human oversight, monitoring, privacy.
- The FDA, the EU AI Act (high-risk, new dates in 2027 and 2028) and the WHO set the frame.

### Exercise

Take the Obermeyer case. Name one other place where a proxy could mislead a model in health (for example, number of visits as a proxy for illness). Who would that proxy disadvantage?

## Next in the series

**Part 5: [the clinical notes lab](/blog/ai-medicine-brain-05-clinical-notes-lab).** We build a small, safe pipeline that extracts medications from synthetic notes and measures its own mistakes.
