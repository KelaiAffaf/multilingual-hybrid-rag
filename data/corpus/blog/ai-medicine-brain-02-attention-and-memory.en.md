---
title: "AI, Medicine & the Brain 02: Attention and Memory, Brains vs Transformers"
summary: Working memory and the context window, the hippocampus and RAG, the neocortex and model weights. How the brain stores what it learns, how an AI agent does it, and what builders can borrow.
date: 2026-10-25
time: 11:00
series: AI, Medicine & the Brain
part: 2
tags: Neuroscience, Memory, Attention, Transformers, RAG
cover: /blog/ai-medicine-brain-02-attention-and-memory/cover.jpg
---

> Part 2 of **AI, Medicine & the Brain**. In [Part 1](/blog/ai-medicine-brain-01-brain-inspired-networks) we compared neurons. Now we compare memory and attention.

## Same words, different machines

AI borrowed two words from psychology: **attention** and **memory**. The words match. The mechanisms don't. Seeing the difference helps you design better agents, because the brain solved some memory problems that agents still struggle with.

![The brain's memory systems next to an AI agent's memory: working memory and the context window, hippocampus and RAG, neocortex and weights, plus two kinds of attention](/blog/ai-medicine-brain-02-attention-and-memory/memory.svg)

## Three kinds of memory in the brain

**Working memory: what you hold right now.** You keep a phone number in mind while you dial it. Working memory is small. The psychologist Nelson Cowan estimated about **four chunks** at once. A chunk can be a digit, a word, or a familiar pattern.

**The hippocampus: fast learning of new episodes.** The hippocampus records what happened today, quickly, after one exposure. The famous patient Henry Molaison (known as H.M.) lost most of his hippocampi in surgery in 1953. Afterwards he could not form new long-term memories of events, yet he kept older memories and could still learn some motor skills.

**The neocortex: slow, general knowledge.** Over days and years, knowledge settles into the neocortex. This is where you know what a cat is without remembering the day you learned it.

In 1995, McClelland, McNaughton and O'Reilly proposed the **complementary learning systems** theory: the hippocampus learns fast, the neocortex learns slowly, and the hippocampus "replays" recent experiences, often during sleep, to teach the neocortex without overwriting older knowledge. That replay is one answer to the [catastrophic forgetting](/glossary/catastrophic-forgetting) problem from Part 1.

## Three kinds of memory in an AI agent

An LLM agent has a surprisingly similar layout.

| Brain | Agent | Speed of update |
|---|---|---|
| Working memory | [Context window](/glossary/context-window) | Every turn |
| Hippocampus | External memory store, [RAG](/glossary/rag) | Seconds |
| Neocortex | Model weights | Only with training or [fine-tuning](/glossary/fine-tuning) |

- **The context window** is what the model sees now. It is much bigger than four chunks, often hundreds of thousands of tokens, but it is wiped between sessions unless you save something.
- **A memory store** (a database, notes, a [vector database](/glossary/vector-database)) is fast to update and lives outside the model. RAG pulls the right pieces back into context when needed.
- **Weights** hold general knowledge. They change only when someone trains the model again.

The lesson from the brain: **you need both a fast system and a slow one.** An agent that only uses its context forgets everything. An agent that tries to put every new fact into its weights is slow, costly, and risks forgetting old skills.

## Two kinds of attention

**Brain attention is selective.** You focus on one voice in a noisy room and filter out the rest. Attention is a limited resource, and focus has a cost: you miss what you are not attending to.

**Transformer attention is all-to-all.** In the 2017 transformer paper "Attention Is All You Need", every token computes a score with every other token, then takes a weighted mix of them. Nothing is truly ignored. It is just weighted low. This costs compute: double the input length and the attention work roughly quadruples.

Long context brings a practical problem. Studies such as "Lost in the Middle" (Liu et al., 2023) found that models use information at the start and end of a long prompt better than information buried in the middle. More context is not the same as more focus.

## What builders can borrow

- **Keep working memory small and clean.** Put the most important instructions at the start or the end. Remove stale tool output.
- **Write things down.** Give agents an external memory: notes, summaries, a task list. This is the agent's hippocampus.
- **Consolidate.** Periodically summarize long histories into short, durable notes, like the brain does during sleep.
- **Retrieve on demand.** Don't stuff everything into context. Search and pull what the current step needs.

These ideas match what I teach in [Build LLM Apps with RAG](/courses/llm-apps-with-rag) and in the [AI agents course](/courses/ai-agents-build-and-evaluate).

### What you learned

- The brain has a small working memory, a fast hippocampus, and a slow neocortex.
- An agent has a context window, an external memory store, and weights.
- Brain attention selects. Transformer attention weighs everything against everything.
- Good agents combine fast and slow memory and keep their context focused.

### Exercise

Count the tokens of a long conversation you had with an assistant using the [token counter](/tools/token-counter). Then write a five-line summary of it. How many tokens did you save? That summary is your agent's "consolidated" memory.

## Next in the series

**Part 3: [AI in medicine today](/blog/ai-medicine-brain-03-ai-in-medicine-today).** Imaging, clinical notes, drug discovery: what actually works, and how we know.
