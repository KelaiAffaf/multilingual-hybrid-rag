---
title: "The LLM Landscape 03: Kinds of Models, from Reasoning to Embeddings"
summary: Reasoning models, small on-device models, multimodal models, embeddings, rerankers, code and speech models, and the mixture-of-experts trick behind today's giants. Pick the kind of model before you pick the brand.
date: 2026-10-24
time: 11:40
series: The LLM Landscape
part: 3
tags: LLMs, Reasoning Models, Embeddings, Multimodal, Mixture of Experts
cover: /blog/llm-landscape-03-kinds-of-models/cover.jpg
---

> Part 3 of **The LLM Landscape**. [Part 2](/blog/llm-landscape-02-the-players) showed who builds the models. Now: what kinds of models they build.

## A toolbox, not a single hammer

When people say "an LLM", they often picture one chatbot. In real systems you'll combine several kinds of models, each with a job. A good RAG app, for example, can use an embedding model to search, a reranker to sort, and a chat model to answer.

![Eight kinds of models: reasoning, small on-device, multimodal, embedding, code, speech, reranker, and image generation](/blog/llm-landscape-03-kinds-of-models/kinds.svg)

## 1. Reasoning models

**What they do.** They "think" before answering: they generate a chain of intermediate steps (planning, trying, checking) and only then the final answer. OpenAI's o1 (2024) made this mainstream, and DeepSeek-R1 (early 2025) showed it could be trained with reinforcement learning on checkable tasks and released openly. Today most frontier families offer a thinking mode or a thinking budget.

**When to use them.** Math, complex code, multi-step planning, hard analysis.

**The catch.** Thinking tokens are tokens: you pay for them, and you wait for them. Don't send a reasoning model to sort emails.

## 2. Small and on-device models

**What they do.** Models from about one to a few tens of billions of parameters. They run on a laptop, a phone, or a single GPU. Tools like Ollama and llama.cpp make running them locally a one-line command.

**When to use them.** Private data that can't leave the device, offline apps, high-volume simple tasks (classify, extract, route), and low latency.

**The catch.** Less knowledge and weaker reasoning. Give them focused tasks and good context.

## 3. Multimodal models

**What they do.** They accept images, audio, PDFs, or video as input alongside text. Most frontier models are now multimodal by default.

**When to use them.** Reading scanned documents, charts, screenshots, invoices; describing images; voice interfaces.

**The catch.** Images and audio also turn into tokens, and they add up fast. Test accuracy on *your* documents: a clean PDF and a phone photo of a stamped form are not the same task.

## 4. Embedding models

**What they do.** They turn text (or images) into a vector, a list of numbers that captures meaning. Similar meanings land close together. See [embeddings](/glossary/embedding) in the glossary.

**When to use them.** Semantic search, RAG, clustering, deduplication, recommendations. Store the vectors in a [vector database](/glossary/vector-database).

**The catch.** Pick one that's good in your languages, and re-embed everything if you switch models: vectors from two embedding models don't mix.

## 5. Rerankers

**What they do.** Given a question and 50 candidate passages, a reranker scores each pair and puts the best on top. Slower than embeddings, but more precise.

**When to use them.** Between retrieval and generation in RAG. It's often the cheapest quality boost you can add.

## 6. Code models

**What they do.** Models tuned on code to write, explain, and fix programs. Coding agents add tools: run the tests, read the error, try again.

**When to use them.** Coding assistants, code review, migrations. Measure them on real repositories, not toy functions (more in Part 5).

## 7. Speech models

**What they do.** Speech-to-text (transcription) and text-to-speech (voices). Some new models handle speech directly, end to end.

**The catch.** Accents and dialects matter enormously. Test with real voices from your users.

## 8. Image generation

Image generators mostly use **diffusion**, a different technology from LLMs: they start from noise and refine it into a picture. They're often paired with an LLM that writes or rewrites the prompt. Good to know when someone calls everything "an LLM".

## Inside today's big models

Two ideas explain a lot of recent launches.

![Dense vs mixture of experts, and how reasoning models spend thinking tokens before answering](/blog/llm-landscape-03-kinds-of-models/moe.svg)

### Mixture of experts (MoE)

In a classic **dense** model, every weight works on every token. In a **mixture-of-experts** model, the layers are split into many "experts", and a small **router** sends each token to only a few of them.

That's why you'll see two numbers on model cards: **total parameters** (all experts, often hundreds of billions or more) and **active parameters** (the ones used per token, much fewer). A model with a trillion total parameters and a few tens of billions active can be as knowledgeable as a giant but run closer to the cost of a mid-size model.

**What it means for you:** active parameters drive speed and cost per token; total parameters drive the memory you need to host it. Self-hosting a big MoE still needs lots of GPU memory.

### Thinking budgets

Reasoning models let you trade cost and latency for quality: a bigger thinking budget often gives better answers on hard problems and wastes money on easy ones. Many APIs let you set the effort level per request. Use it.

## Common mistakes

- **One model for everything.** Use embeddings for search, a small model for routing, a strong model for the hard step.
- **Reasoning on by default.** Turn it on where your evals show it helps.
- **Judging a model by total parameters.** Look at active parameters, benchmarks on your task, and price.
- **Mixing embedding models.** One index, one embedding model.

## Your recap card

![Recap card: kinds of models, reasoning, small, multimodal, embedding, code, MoE](/blog/llm-landscape-03-kinds-of-models/recap.jpg)

### What you learned

- Reasoning models think before answering; you pay for the thinking.
- Small models run locally and handle focused, high-volume tasks.
- Multimodal models read images, audio, and documents; test on your real files.
- Embeddings power search; rerankers sort the results.
- Mixture of experts: total parameters ≠ active parameters.

### Exercise

Draw your current or planned AI feature as boxes. For each box, write which *kind* of model it needs (chat, reasoning, small, embedding, reranker, speech). If one big model sits in every box, find one box a smaller or different model could take.

## Next in the series

**Part 4: beyond English.** Why Arabic and its dialects are harder for LLMs, the Arabic-first models, and how to test in the language your users actually write.
