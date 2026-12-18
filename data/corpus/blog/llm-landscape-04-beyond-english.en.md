---
title: "The LLM Landscape 04: Beyond English, Arabic, Dialects, and Darija"
summary: Why Arabic is harder for LLMs than its speaker count suggests, the Arabic-first models (Jais, Falcon-H1 Arabic, ALLaM, Fanar, Atlas-Chat), the leaderboards that test them properly, and how to build a dialect test set of your own.
date: 2026-10-24
time: 11:30
series: The LLM Landscape
part: 4
tags: LLMs, Arabic NLP, Darija, Multilingual, Benchmarks
cover: /blog/llm-landscape-04-beyond-english/cover.jpg
---

> Part 4 of **The LLM Landscape**. [Part 3](/blog/llm-landscape-03-kinds-of-models) covered the kinds of models. Now, a question close to my heart: how well do they speak *our* languages?

## One language on paper, many in real life

Arabic has hundreds of millions of speakers. You'd expect LLMs to handle it as well as French or Spanish. Often they don't, and the reason isn't only data volume. It's that "Arabic" is really several ways of writing and speaking at once.

![Why Arabic is harder for LLMs: MSA, dialects, Arabizi and code-switching; more tokens, less data, translated benchmarks; and what helps](/blog/llm-landscape-04-beyond-english/arabic.svg)

- **Modern Standard Arabic (MSA).** News, books, official documents. This is what most training data and most benchmarks contain.
- **Dialects.** Gulf, Egyptian, Levantine, Maghrebi, and many more. This is what people actually type in messages, comments, and support chats. Algerian and Moroccan Darija are far from MSA in vocabulary and grammar.
- **Arabizi.** Arabic written in Latin letters, with numbers for missing sounds:
  - 3 for ع
  - 7 for ح
  - 9 for ق
- **Code-switching.** One sentence, two or three languages. In Algeria, a message can mix Darija, French, and a bit of English without blinking.

A model can be excellent in MSA and still stumble on a customer writing "rani nestanna f la commande ta3i".

## What goes wrong

**1. The token tax.** Tokenizers are mostly trained on English-heavy text, so Arabic often needs more tokens for the same idea. More tokens means a higher bill, slower answers, and less room in the context window. Try the exercise from Part 1, or paste a sentence into my [token counter](/tools/token-counter): the difference is visible right away.

**2. Less training data, especially for dialects.** The web has plenty of MSA, far less written Darija, and much of it is short, informal, and inconsistent in spelling.

**3. Translated benchmarks.** Many Arabic tests are translated from English. They miss cultural knowledge and dialects, and translation errors creep in. When TII built its **QIMMA** leaderboard in 2026, it checked the benchmarks themselves first and found problems even in native ones: wrong gold answers, encoding errors, inconsistent labels.

**4. Averages hide gaps.** A model can top an Arabic leaderboard's average and still fail on Gulf, Egyptian, or Maghrebi text. Always look at the breakdown.

## The Arabic LLM map

![The Arabic LLM map: Arabic-first models, strong multilingual generalists, and where to compare them](/blog/llm-landscape-04-beyond-english/map.svg)

### Arabic-first models

- **Jais** (Inception, part of G42, with MBZUAI, UAE). One of the first large Arabic-centric models, trained from scratch on Arabic and English. **Jais 2** ranks among the top models on recent Arabic leaderboards.
- **Falcon-H1 Arabic** (TII, Abu Dhabi). Arabic-adapted versions of the Falcon-H1 family in several sizes, released openly.
- **ALLaM** (developed by SDAIA, now run by HUMAIN, Saudi Arabia). Trained on a large Arabic and English corpus; strong on Arabic knowledge tests.
- **Fanar** (QCRI at Hamad Bin Khalifa University, Qatar). Arabic-centric models, including a multimodal version.
- **Atlas-Chat** (MBZUAI). Models built specifically for **Moroccan Darija**, a good example of dialect-first work.

### What about Algerian Darija?

Honestly: very few models target it directly. For classification tasks, encoder models like **DziriBERT** (trained on Algerian text) have been used for years. For generation, your best bet today is to test strong multilingual models and Maghrebi-aware ones on your own examples, and to consider fine-tuning a small open model on your data.

### Strong multilingual generalists

Don't ignore the big families. **Qwen** models top parts of the QIMMA leaderboard, **Gemma** gives you small local options, and the frontier APIs (**Claude, GPT, Gemini**) are strong in MSA and often decent in dialects. The only way to know for your case is to test.

### Where to compare

- **Open Arabic LLM Leaderboard (OALL).** Started by TII on Hugging Face. Version 2 moved to native Arabic benchmarks.
- **QIMMA** (TII, 2026). Validates benchmarks before scoring models, covers seven domains including culture, law, medicine, poetry, and coding.
- **ArabicMMLU.** School and exam questions from Arabic-speaking countries, written in Arabic, not translated.
- **Your own test set.** The only leaderboard that measures *your* users.

## Build your dialect test set

This is the most useful hour you'll spend this month.

1. **Collect 50 real messages** from your users or your context: support tickets, comments, voice transcripts. Remove personal data.
2. **Cover the variety:** MSA, your dialect, Arabizi, and mixed Darija-French.
3. **Write the expected result** for each one: the right category, the right extraction, or a reference answer.
4. **Run every candidate model** on the same set, several times.
5. **Score per variety**, not only the average. Note the token count too: it's your cost.

You'll learn more from those 50 messages than from any leaderboard.

## Common mistakes

- **Testing only in MSA.** Your users don't write like a newspaper.
- **Trusting a translated benchmark.** Prefer native ones, and your own set.
- **Forgetting the token tax.** Compare cost per message, not only per token.
- **Normalizing away the dialect.** Converting Darija to MSA before the model sees it can lose meaning. Test both ways.

## Your recap card

![Recap card: beyond English, Arabic, dialects, Arabizi, Arabic LLMs, benchmarks](/blog/llm-landscape-04-beyond-english/recap.jpg)

### What you learned

- Arabic means MSA, many dialects, Arabizi, and code-switching, often in one conversation.
- Arabic text often costs more tokens, and dialects have far less training data.
- Translated benchmarks miss culture and dialect; averages hide dialect gaps.
- Arabic-first models: Jais, Falcon-H1 Arabic, ALLaM, Fanar, and Atlas-Chat for Moroccan Darija.
- Compare with OALL, QIMMA, ArabicMMLU, and above all your own dialect test set.

### Exercise

Build the 50-message test set above for one real use case. Run two models: one Arabic-first, one multilingual generalist. Share the per-dialect scores with your team; it's the fastest way to end a "which model?" debate.

## Go deeper

My course **[LLMs for Arabic and Darija](/courses/llms-for-arabic-and-darija)** covers this in depth: tokenization, dialect data, evaluation, and fine-tuning a small open model for North African Arabic.

**Next in the series, Part 5:** how to read a benchmark without being fooled.
