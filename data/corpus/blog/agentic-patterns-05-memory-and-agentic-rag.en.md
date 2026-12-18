---
title: "Agentic Patterns 05: Memory and Agentic RAG: What Your Agent Knows, and Keeps"
summary: Four kinds of memory, why most memory bugs are write bugs, retrieval as a graded loop instead of a single step, and how to keep long runs from drowning in their own history.
date: 2026-10-16
time: 11:20
series: Agentic Design Patterns
part: 5
tags: AI Agents, Design Patterns, Memory, RAG, Context Engineering
cover: /blog/agentic-patterns-05-memory-and-agentic-rag/cover.jpg
---

> This series is a free taste of my course **[Agentic Design Patterns: From the Loop to Production](/courses/agentic-design-patterns)**. This post covers module 5, where in the course you give your agent memory across sessions and a retrieval loop that checks its own results.

## Useful once, or useful every day?

An agent without memory is like a brilliant tutor with amnesia: wonderful for an hour, then you explain everything again tomorrow. Memory is what turns a clever demo into something people come back to. It's also where some of the strangest bugs live.

![Four kinds of memory around a memory manager, and agentic RAG as a loop](/blog/agentic-patterns-05-memory-and-agentic-rag/diagram.svg)

## Four kinds of memory

| Memory | What it holds | Where it lives |
| --- | --- | --- |
| **Working** | Everything the model sees right now | The context window |
| **Episodic** | What happened in past runs: "last time, we did X" | Logs or summaries, found by recency or similarity |
| **Semantic** | Facts: user preferences, documents, profiles | A database or vector store |
| **Procedural** | How to do things: instructions, good examples | The system prompt, versioned, and few-shot examples |

Working memory is the desk from my [AI Agents series](/blog/ai-agents-04-scaling-ai-agents): small, precious, and always getting messy. The other three are shelves. The agent reads from them into working memory when it needs something.

## Most memory bugs are write bugs

Reading gets all the attention, but the hard part is **writing**: deciding what's worth remembering. Two classic failures:

- **Saving everything.** Every message becomes a "memory", retrieval returns noise, and the agent quotes something irrelevant from three weeks ago.
- **Saving nothing useful.** The agent "remembers" that the user said hello, and forgets they're allergic to... deadlines on Fridays.

A write policy fixes both. Be explicit about what gets saved:

```python
class MemoryNote(BaseModel):
    kind: Literal["preference", "fact", "decision"]
    text: str            # one short sentence
    source_run: str      # where it came from

def maybe_remember(conversation):
    notes = llm(EXTRACT_DURABLE_FACTS, conversation, schema=list[MemoryNote])
    for note in notes:
        if not already_known(note):
            store.save(note)
```

And let users see and edit what the agent remembers about them. It builds trust, and they'll fix your write bugs for free.

## Agentic RAG: retrieval as a loop

Classic RAG retrieves once and answers, even when the retrieved chunks are useless. Agentic RAG makes retrieval a step the agent controls, with a check at each stage:

1. **Rewrite the query.** Users ask "what about the second one?" Turn it into something searchable.
2. **Retrieve** from the right source: vectors, keywords, SQL, or the web.
3. **Grade the results.** Are they relevant? Is there enough to answer?
4. **If weak, try again:** rewrite, change source, or admit you don't know.
5. **Grounding check:** does every claim in the answer trace to a retrieved chunk?
6. **Answer with citations.**

```python
query = rewrite(question, history)
for attempt in range(3):
    chunks = retrieve(query, source=pick_source(query))
    grade = llm(GRADE, question, chunks, schema=Grade)     # relevant + enough?
    if grade.enough:
        answer = llm(ANSWER_WITH_CITATIONS, question, chunks)
        if all_claims_grounded(answer, chunks):
            return answer
    query = rewrite(question, history, feedback=grade.missing)
return "I couldn't find this in the documents. Here's what I checked: ..."
```

That last line matters. "I don't know, and here's where I looked" beats a confident wrong answer every single time.

## Context compaction for long runs

Long-running agents fill their context window. Compaction replaces older turns with a short summary while keeping recent messages intact. A good summary keeps:

- the goal and what "done" means
- decisions made, and why
- open questions
- exact identifiers: order numbers, file paths, names
- the resources already touched

Keep the full history in a store, so the agent can fetch an old detail if it ever needs it. Bad compaction loses the one detail the agent needs at step 40.

## Common mistakes

- **One vector store for everything.** Different kinds of memory need different stores and different read rules.
- **No write policy.** Memory turns into a junk drawer.
- **Retrieve once, answer anyway.** Grade, retry, or say you don't know.
- **Summaries that drop IDs.** Keep identifiers exact.

## Your recap card

![Recap card: memory and knowledge, working, episodic, semantic, procedural, agentic RAG](/blog/agentic-patterns-05-memory-and-agentic-rag/recap.jpg)

### What you learned

- Four memories: working, episodic, semantic, procedural.
- Most memory bugs are write bugs: save on purpose, and let users see their memory.
- Agentic RAG rewrites, retrieves, grades, retries, and checks grounding before answering.
- Compaction keeps long runs alive; keep exact IDs and the full history in a store.

### Exercise

Take a RAG app you've built (or the one from my course [Build LLM Apps with RAG](/courses/llm-apps-with-rag)). Add a grading step after retrieval and a "not found" answer. Run 20 questions, including 5 that the documents can't answer. Count how many confident wrong answers disappear.

## Go deeper in the full course

In **module 5** of [Agentic Design Patterns](/courses/agentic-design-patterns), you add episodic and semantic memory with a write policy, build a graded retrieval loop, and add compaction, so your agent stays useful from one session to the next.

**Next in the series, the finale:** how to evaluate an agent's path, not only its answer, and the runtime that keeps it alive in production. See you in Part 6.
