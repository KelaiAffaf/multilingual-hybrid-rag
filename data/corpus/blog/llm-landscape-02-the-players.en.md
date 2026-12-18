---
title: "The LLM Landscape 02: The Players, Closed Labs, Open Weights, and Regional Models"
summary: Who builds the models you use, as of October 2026. The closed frontier labs, the open-weight families, the Arabic-first models, what "open" really means, and why every lab ships three sizes.
date: 2026-10-24
time: 11:50
series: The LLM Landscape
part: 2
tags: LLMs, Open Weights, Model Providers, Licenses
cover: /blog/llm-landscape-02-the-players/cover.jpg
---

> Part 2 of **The LLM Landscape**. In [Part 1](/blog/llm-landscape-01-what-is-an-llm) we opened the box. Now: who makes these boxes?

## Learn the families, not the version numbers

Here's a tip that will save you time: don't memorize version numbers. They change too fast. Between the day this is written and the day you read it, at least one lab will have shipped something new.

What stays stable are the **families**: who builds them, how open they are, and what they're good at. That's the map we'll draw today. The snapshot is from **October 2026**; always check the provider's model page before you decide.

![The players in October 2026: closed frontier labs, open-weight families, and regional and Arabic-first models](/blog/llm-landscape-02-the-players/players.svg)

## The closed frontier labs

These labs train the largest models and offer them through an API and their own apps. You call the model; you never download it.

- **Anthropic: Claude.** Three main tiers: **Opus** (most capable), **Sonnet** (the balanced default, popular for coding and agents), and **Haiku** (fast and cheap). The 5.5 generation shipped in September and October 2026. Anthropic also has a more capable **Fable** tier.
- **OpenAI: GPT.** The GPT-6 family arrived in September 2026, again in several tiers from a top model to a very cheap one, plus ChatGPT on top.
- **Google: Gemini.** The Gemini 3.x Flash models are the widely available workhorses, multimodal and long-context, and a newer Gemini 4 model started with limited access. Google also builds the open Gemma family (below).
- **xAI: Grok.** The Grok 4.x line, available through the API and inside X.

What they have in common: the strongest results on hard reasoning and agentic benchmarks, managed infrastructure, and the least control for you. Your data goes to their servers, under their terms.

## The open-weight families

Here you can **download the weights** and run the model on your own hardware or a cloud of your choice. This is where much of the 2025–2026 excitement happened, with Chinese labs leading many open-weight leaderboards.

- **Meta: Llama.** The family that popularized open weights. Llama 4.5 (June 2026) refreshed the Llama 4 models. Meta has also launched a closed model, so watch which product you're actually using.
- **Alibaba: Qwen.** Every size, from tiny models that run on a laptop to giant mixture-of-experts models, many under Apache 2.0. A favorite starting point for fine-tuning, and strong in many languages, Arabic included.
- **DeepSeek.** Its R1 reasoning model shook the industry in early 2025. The V4 family uses the permissive MIT license and very low API prices.
- **Mistral.** The European lab, with Apache 2.0 models for many sizes and an enterprise API.
- **Z.ai: GLM** and **Moonshot: Kimi.** Very large open models aimed at agentic coding and long, tool-heavy tasks. Kimi K3 (July 2026) has open weights at a scale only a serious cluster can serve.
- **Google: Gemma.** Small, efficient open models that run locally.
- **AI2: OLMo.** "Fully open": the weights, the training data, and the training code are all public, which makes it ideal for research and teaching.

A practical note: the biggest open models are open, but not *small*. A model with trillions of parameters needs a rack of GPUs. "Open" gives you the right to run it, not the hardware.

## Regional and Arabic-first models

Governments and research centers, especially in the Gulf, now train models with Arabic as a first-class language: **Jais** (Inception and MBZUAI, UAE), **Falcon** and **Falcon-H1 Arabic** (TII, UAE), **ALLaM** (now run by HUMAIN, Saudi Arabia), and **Fanar** (QCRI, Qatar). They lead on many Arabic cultural and linguistic tasks. Part 4 is all about them.

## How open is "open"?

"Open source" gets used loosely. In practice, there's a spectrum:

![The openness spectrum from closed API to fully open, and the large, medium and small tiers every lab ships](/blog/llm-landscape-02-the-players/open.svg)

1. **Closed API.** You call it, you never see the weights.
2. **Open weights, custom license.** You can download them, but the license may restrict use: user caps, acceptable-use rules, attribution. Llama's community license is an example.
3. **Open weights, standard license.** Apache 2.0 or MIT: commercial use and modification allowed with very few conditions.
4. **Fully open.** Weights plus data plus training code.

**Your rule:** read the license before you build a product on a model. "I found it on Hugging Face" is not a legal strategy.

### Closed or open: the real trade-offs

| | Closed API | Open weights |
| --- | --- | --- |
| **Top capability** | Usually ahead on the hardest tasks | Close behind, sometimes level |
| **Data control** | Your data goes to the provider | Stays on your servers |
| **Cost** | Pay per token, nothing to run | Pay for GPUs and the people to run them |
| **Customization** | Prompting, some fine-tuning | Full fine-tuning, any change you want |
| **Stability** | Models get updated or retired | A version stays exactly as you downloaded it |

Many teams use both: a closed frontier model for the hardest steps, an open model for private data or high volume.

## Every lab ships three sizes

Look at any family and you'll find tiers: **large** (hardest tasks, slowest, priciest), **medium** (the everyday default), and **small** (fast and cheap for high volume). Same API, same prompt format, so switching is one line of code.

**Your rule:** start with the medium tier. Move up only for the steps your evals show are too hard; move down for the steps where the small model still passes. Part 6 turns this into a method.

## Common mistakes

- **Choosing by brand loyalty.** The best model for your task changes every few months. Keep your code model-agnostic.
- **"Open" = free.** Running a large open model costs GPUs, engineering time, and monitoring.
- **Ignoring the license.** Check commercial use, user limits, and acceptable-use terms.
- **Testing only the top tier.** The medium or small tier is often good enough, at a fraction of the price.

## Your recap card

![Recap card: the players, closed labs, open weights, tiers, Arabic models](/blog/llm-landscape-02-the-players/recap.jpg)

### What you learned

- Four closed frontier labs: Anthropic, OpenAI, Google, xAI.
- Open-weight families: Llama, Qwen, DeepSeek, Mistral, GLM, Kimi, Gemma, and the fully open OLMo.
- Arabic-first models exist: Jais, Falcon-H1 Arabic, ALLaM, Fanar.
- Openness is a spectrum. Read the license.
- Every family has large, medium, and small tiers. Start in the middle.

### Exercise

Pick one task from your work. Choose three candidates: one closed medium-tier model, one open model of your choice, and one small model. Write down for each: price per million tokens, license, and where your data would go. You'll test them properly in Part 6.

## Next in the series

**Part 3: kinds of models.** Reasoning models, small models, multimodal, embeddings, mixture of experts, and why you shouldn't send a reasoning model to sort your emails.
