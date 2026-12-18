---
title: "The LLM Landscape 01: What an LLM Really Is, in Plain Words"
summary: Tokens, the transformer, pre-training, post-training, and the knobs you control. A clear mental model of what happens between your prompt and the answer, before we tour the models themselves.
date: 2026-10-24
time: 12:00
series: The LLM Landscape
part: 1
tags: LLMs, Fundamentals, Transformers, Tokens, Training
cover: /blog/llm-landscape-01-what-is-an-llm/cover.jpg
---

> **The LLM Landscape** is a six-part series: what LLMs are, who makes them, the kinds of models, Arabic and multilingual models, how to read benchmarks, and how to choose. Start here, even if you already use LLMs every day.

## Before the map, the territory

New models arrive every week. Names change, version numbers jump, and every launch claims a new record. It is easy to feel lost.

Here is the good news: underneath the noise, every [large language model](/glossary/llm) works the same way. Once you understand that one mechanism, every launch becomes easier to read. So let's open the box.

## It predicts the next token. That's it. (And that's a lot.)

An LLM does one thing: given some text, it predicts what comes next, one small piece at a time. Everything else (answering questions, writing code, calling tools) is built on top of that single skill.

![From your text to the next token: tokenizer, token IDs, embeddings, transformer, probabilities, pick one token, append and repeat](/blog/llm-landscape-01-what-is-an-llm/inference.svg)

Let's walk through the picture.

**1. Tokens.** The model never sees letters or words. A **tokenizer** cuts your text into [tokens](/glossary/token): whole words, pieces of words, punctuation. In English, a token is roughly three quarters of a word. "Unbelievable" might become `un`, `believ`, `able`. Each token gets an ID number.

**2. Embeddings.** Each ID becomes a long list of numbers, a vector. Similar meanings end up with similar vectors. This is how numbers start to carry meaning.

**3. The transformer.** The vectors flow through dozens of layers. The key ingredient is **attention**: at each layer, every token looks at the other tokens and decides which ones matter for it. In "the bank of the river", attention helps "bank" look at "river" and not at "money". This architecture comes from the 2017 paper *Attention Is All You Need* (Vaswani et al.), and almost every LLM today still uses it.

**4. Probabilities.** At the end, the model outputs a score for every token in its vocabulary: "is" 41%, "was" 22%, "helps" 9%, and so on.

**5. Pick, append, repeat.** One token is picked, added to the text, and the whole process runs again. A 500-word answer is hundreds of these loops. That's why answers stream word by word, and why longer answers cost more.

### Why this matters for you

- **The model is a very good guesser, not a database.** It produces the most plausible continuation. When the plausible thing is false, you get a [hallucination](/glossary/hallucination). Your system has to check facts, not trust them.
- **Everything is tokens.** Prices, limits, and speed are all counted in tokens. Some languages need more tokens than others for the same idea (more on that in Part 4).
- **The [context window](/glossary/context-window) is all it sees.** The system prompt, the conversation, documents, tool results, and the answer must all fit in one window, measured in tokens. Today's large models accept hundreds of thousands to about a million tokens, but more context costs more and can bury the important line.

## How a model is made

If prediction is the engine, training is how it learned to drive.

![How a model is made: pre-training on trillions of tokens gives a base model; post-training with instruction tuning, preference tuning and reinforcement learning gives an assistant; then inference knobs](/blog/llm-landscape-01-what-is-an-llm/training.svg)

### Stage 1: Pre-training, where knowledge comes from

The model reads a huge pile of text (web pages, books, code, papers), measured in **trillions of tokens**, and practices one exercise: predict the next token, check the real one, adjust its weights a tiny bit. Repeat, for months, on thousands of GPUs.

The result is a **base model**. It knows a lot about language, facts, and code, but it doesn't follow instructions. Ask it "What is the capital of Algeria?" and it might continue with "What is the capital of Tunisia?", because a list of quiz questions is a plausible continuation.

### Stage 2: Post-training, where manners come from

Post-training turns the base model into an assistant. It uses far less data, but carefully chosen:

- **Instruction tuning (SFT).** Thousands of examples of good answers to instructions. The model learns the format: question in, helpful answer out.
- **Preference tuning (RLHF, DPO).** People (or models) compare two answers and pick the better one. The model learns to prefer helpful, honest, safe responses.
- **Reinforcement learning on checkable tasks.** For math and code, an answer can be verified automatically. Rewarding correct answers teaches the model to work through problems step by step. This is where today's **reasoning models** come from; Part 3 covers them.

This split explains a lot. **Knowledge** mostly comes from pre-training, so a model can't know about events after its training data was collected, its *knowledge cutoff*. **Behavior** comes from post-training, which is why two models built on similar data can feel very different to use.

### Stage 3: Inference, the knobs you control

When you call a model, you don't change its weights. You control:

- **[Temperature](/glossary/temperature).** Low means focused and repeatable; high means more varied. Use low for extraction and classification, higher for brainstorming.
- **Max tokens.** A cap on answer length, and so on cost.
- **System prompt.** The role, the rules, the format.
- **Tools.** Functions the model may ask your code to run.

Want to change behavior more deeply? You can [fine-tune](/glossary/fine-tuning) a model on your own examples, but try a better prompt and [RAG](/glossary/rag) first. They are cheaper and easier to update.

## Common misunderstandings

- **"It looks things up."** Not by default. It predicts from what it learned. Search and RAG are things your system adds.
- **"It remembers our last chat."** The model has no memory between calls. Apps add memory by putting past information back into the context.
- **"Bigger context means it reads everything carefully."** Long context helps, but models can still miss a detail in the middle. Send what matters, not everything.
- **"Temperature 0 makes it correct."** It makes it more repeatable. Repeatably wrong is still wrong.

## Your recap card

![Recap card: what is an LLM, tokens, attention, pre-training, post-training, inference](/blog/llm-landscape-01-what-is-an-llm/recap.jpg)

### What you learned

- An LLM predicts the next token, then repeats, one token at a time.
- Text becomes tokens, tokens become vectors, and attention mixes context across layers.
- Pre-training on trillions of tokens gives knowledge; post-training gives manners and reasoning.
- You control the output with temperature, max tokens, the system prompt, and tools.
- It's a very good guesser, not a database: your system checks.

### Exercise

Open any tokenizer playground (most model providers have one) and paste the same sentence in English, French, and Arabic. Count the tokens for each. Keep the numbers: you'll need them in Part 4.

## Next in the series

**Part 2: the players.** Who builds these models, what "open weights" really means, and why every lab ships three sizes. If you want to build with LLMs right away, my course [Build LLM Apps with RAG](/courses/llm-apps-with-rag) starts from exactly this mental model.
