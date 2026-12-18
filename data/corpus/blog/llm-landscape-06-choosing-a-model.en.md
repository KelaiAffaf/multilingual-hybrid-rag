---
title: "The LLM Landscape 06: Choosing the Right Model for Your Project"
summary: The series finale. Four questions that narrow the choice in minutes, an eval routine that settles it, routing between several models, and the cost levers that cut your bill without cutting quality.
date: 2026-10-24
time: 11:10
series: The LLM Landscape
part: 6
tags: LLMs, Model Selection, Cost, Routing, Production
cover: /blog/llm-landscape-06-choosing-a-model/cover.jpg
---

> The final part of **The LLM Landscape**. We've covered [what LLMs are](/blog/llm-landscape-01-what-is-an-llm), [who makes them](/blog/llm-landscape-02-the-players), [the kinds of models](/blog/llm-landscape-03-kinds-of-models), [Arabic and dialects](/blog/llm-landscape-04-beyond-english), and [benchmarks](/blog/llm-landscape-05-reading-benchmarks). Time to choose.

## "Which model should I use?"

It's the most common question in AI engineering, and the honest answer is: it depends, but on only four things. Answer them in order and you'll go from fifty candidates to two or three in minutes. Then your evals decide.

![Choosing a model in four questions: data privacy, task difficulty, volume and latency, language and file needs, then eval and keep the cheapest that passes](/blog/llm-landscape-06-choosing-a-model/choose.svg)

## Question 1: Can the data leave your servers?

Health records, legal files, customer data under strict contracts, government work: sometimes the answer is no.

- **No:** you need **open weights, self-hosted** (or a provider that runs open models inside your environment). Qwen, Gemma, Mistral, Llama, and DeepSeek families all have options. Size the hardware before you promise anything.
- **Yes, with conditions:** check the provider's data terms. Many offer no-training guarantees, regional hosting, and zero data retention on business plans.
- **Yes:** the whole map is open to you.

## Question 2: Is the task hard and multi-step?

- **Hard** means agents, complex coding, analysis across many documents, multi-step plans. Start with a **large or medium frontier tier**, possibly with reasoning on.
- **Not hard** means one clear step: classify, extract fields, summarize, translate, answer from provided context. A small or medium model usually does it.

## Question 3: High volume or real-time?

Millions of calls a month, or answers needed in under a second?

- **Yes:** the **small tier** of a frontier family, or a small open model. Latency and cost dominate.
- **No:** you have room to pay for quality.

## Question 4: Language, files, or speech?

- **Language:** Arabic, Darija, French? Run your dialect test set from Part 4.
- **Files:** scanned PDFs, images, charts? You need a strong multimodal model; test on your real documents.
- **Context size:** whole contracts or codebases in one request? Check the context window, and test whether quality holds at that length.
- **Speech:** check transcription quality on your users' accents.

## Then: let the evals decide

The four questions give you a shortlist. Your eval set picks the winner:

1. **Run your 20–50 real tasks** on each shortlisted model, several times each.
2. **Record quality, cost per task, and latency** side by side.
3. **Try one size smaller** than your favorite. If it still passes, take it.
4. **Keep the cheapest model that passes**, and write down why. Next quarter you'll re-run the same test on new models.

**Your rule:** models are replaceable. Make switching cheap: keep prompts in files, call models through one internal function, and keep the eval set in your repository.

## Use more than one model

The best production systems rarely use a single model.

![Routing requests by difficulty to small or large models, and four cost levers: prompt caching, batch API, shorter context, smaller model](/blog/llm-landscape-06-choosing-a-model/route.svg)

### Route by difficulty

A **router** (a small model or plain rules) looks at each request:

- **Easy** → small model: fast and cheap.
- **Hard** → large model: slower, smarter.
- **Unsure** → ask the user a clarifying question rather than guess.

Log every routing decision and include routing cases in your evals. A bad router quietly sends hard questions to the small model.

### Pull the cost levers

- **Prompt caching.** If many requests share a long prefix (system prompt, documents, tool definitions), providers can cache it and charge much less for the repeated part. Put the stable content first.
- **Batch APIs.** Not urgent? Batch jobs often cost about half price and return within hours.
- **Shorter context.** Send only what helps. Retrieval beats pasting everything.
- **Smaller model.** If evals still pass, the cheapest lever of all.

## A worked example

Say you're building a support assistant for an Algerian e-commerce site:

1. **Data can leave?** Yes, with a no-training agreement. API models allowed.
2. **Hard?** Mostly not: order status, returns policy. A few complex complaints.
3. **Volume?** Thousands of chats a day, answers needed fast. Small tier for most.
4. **Language?** Darija, French, Arabizi. Run the dialect test set.

Result: a small, fast model for the common questions, routing to a medium model for complaints and refunds, retrieval over the policy pages, and a human handoff for anything about money. The eval set has 50 real messages in Darija and French, re-run every time a model changes.

## Common mistakes

- **Choosing before defining the task.** Write the 20 tasks first.
- **One model for everything.** Route.
- **Ignoring total cost.** Cost per *successful* task, not per token.
- **Hard-coding a model name everywhere.** One function, one config line.

## Your recap card

![Recap card: choosing a model, privacy, difficulty, volume, language, evals, routing, cost levers](/blog/llm-landscape-06-choosing-a-model/recap.jpg)

### What you learned

- Four questions narrow the choice: data privacy, difficulty, volume, language and files.
- Your eval set picks the winner: quality, cost, and latency side by side.
- Try one size smaller, and keep the cheapest model that passes.
- Route by difficulty and log every route.
- Caching, batching, shorter context, and smaller models cut the bill.

### Exercise, the series finale

Pick one real feature. Answer the four questions in writing, build a shortlist of three models, and run your eval set on them. Write a one-page decision note: the winner, the runner-up, the cost per successful task, and when you'll re-test. That page is worth more in a job interview than any certificate.

## Thank you for reading the series

Six parts, twelve diagrams, and a lot of coffee. If it helped, share it with a friend who keeps asking "which model should I use?".

## Go deeper

Ready to build? My course **[Build LLM Apps with RAG](/courses/llm-apps-with-rag)** takes you from model choice to a deployed app, and **[LLMs for Arabic and Darija](/courses/llms-for-arabic-and-darija)** focuses on our languages. Not sure where to start? The [learning paths](/paths) will point you, and the [free class](/free-class) is a good first hour.
