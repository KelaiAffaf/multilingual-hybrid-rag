---
title: "AI Agents 03: Recipe or Improv? Pre-Planned (AOT) vs Dynamic (JIT) Workflows"
summary: Pre-planned workflows are predictable but rigid. Dynamic agents are creative but unpredictable. Here's why, and how the best systems mix both.
date: 2026-10-15
time: 17:40
series: AI Agents, Explained Over Coffee
part: 3
tags: AI Agents, Workflows, Orchestration, Reliability
cover: /blog/ai-agents-03-aot-vs-jit-workflows/cover.jpg
---

## Two ways to bake a chocolate cake

Picture two bakers.

The first follows a recipe card. 200 g chocolate, 3 eggs, 25 minutes at 180°C. Every cake comes out the same. Reliable, a little boring, and if the shop runs out of eggs, she's stuck.

The second opens the fridge and improvises. No eggs? Yogurt works. Someone's allergic to nuts? She adapts. Her cakes can be amazing, and once in a while, something very strange comes out of the oven.

AI workflows come in the same two flavors, and choosing between them is one of the most important design decisions you'll make.

## The two flavors

**Pre-planned (AOT, "ahead of time"):** you decide the steps in advance, in code. The model does the work inside each step, but the order, the branches, and the exits are fixed.

**Dynamic (JIT, "just in time"):** the model decides the next step at runtime, based on what it sees. This is the think, act, observe loop from [Part 1](/blog/ai-agents-01-what-is-an-ai-agent).

The names come from compilers: ahead-of-time compilation fixes everything before running, just-in-time compilation decides while running.

![AOT workflows follow a fixed path designed in advance; JIT agents choose their next step at runtime; hybrid systems put agentic steps inside a fixed skeleton](/blog/ai-agents-03-aot-vs-jit-workflows/diagram.svg)

## Pre-planned (AOT) in code

Say you process support emails. Every email goes through the same steps:

```python
def handle_email(email: str) -> dict:
    category = llm(f"Classify this email as billing, bug, or other:\n{email}")

    if category == "billing":
        answer = llm(f"Draft a billing reply using our refund policy:\n{email}")
    elif category == "bug":
        ticket = create_ticket(email)                   # plain code, no model
        answer = llm(f"Confirm ticket {ticket.id} politely:\n{email}")
    else:
        return {"route": "human"}

    if not passes_checks(answer):                       # a fixed quality gate
        return {"route": "human"}
    return {"route": "send", "answer": answer}
```

The model is used three times, but **your code decides the path**. You can draw it, test every branch, and predict the cost.

## Dynamic (JIT) in code

Now say the task is open-ended: *"Research our top competitor and summarize their pricing."* You can't know the steps in advance. Maybe it takes two searches, maybe ten.

```python
tools = {"web_search": web_search, "read_page": read_page}
summary = run_agent("Summarize our top competitor's pricing.", tools, max_steps=12)
```

The model chooses which tool to call, how many times, and when to stop. Flexible and creative, and you can't fully predict the path.

## Why does each one behave this way?

Here's the "why" behind the trade-off, the part that took me the longest to really understand.

**AOT is deterministic because the decisions live in code.** Code does the same thing every time. The model only fills in content inside steps you designed, so the structure never surprises you. But code can only handle the situations you imagined. A case you didn't plan for falls through to "other."

**JIT is creative because the decisions live in the model.** At every step, the model reads the full situation and picks the next move, so it can handle cases you never imagined. But models are probabilistic: the same input can lead to a different path, a different number of steps, a different cost. And every extra step is another chance for a small mistake to grow into a big one.

In short: **whoever makes the decisions brings their personality.** Code is reliable and literal. Models are adaptable and sometimes surprising.

## Side by side

| | Pre-planned (AOT) | Dynamic (JIT) |
| --- | --- | --- |
| Who decides the steps | Your code | The model |
| Same input, same path | Yes | Not always |
| Handles surprises | Poorly | Well |
| Cost and speed | Predictable | Varies per run |
| Testing | Test each branch | Test with many runs and evals |
| Best for | Repeated, well-known processes | Open-ended, varied tasks |

## The secret: mix them

The best production systems I've seen, and the ones I build in my daily work, are **hybrids**: a fixed skeleton with small, controlled pockets of improvisation.

```python
def process_document(doc):
    text = extract_text(doc)                          # fixed step (code)
    fields = run_agent(                               # dynamic pocket
        f"Extract supplier, dates, and amounts from:\n{text}",
        tools={"lookup_supplier": lookup_supplier},
        max_steps=6,
    )
    if not validate(fields):                          # fixed gate (code)
        return send_to_human(doc, fields)
    return save(fields)                               # fixed step (code)
```

The skeleton gives you predictability: the document always goes extract, then reason, then validate, then save. The agent pocket gives you flexibility exactly where the input is messy.

Think of it like a recipe with one line that says: *"decorate however you like."* The cake always bakes. The decoration is where the creativity goes.

## How to choose, in four questions

1. **Can I draw the steps on a whiteboard?** If yes, start with AOT.
2. **Does the task change a lot from one input to the next?** If yes, you need some JIT.
3. **What happens if it goes wrong?** Higher stakes, more fixed structure and more checks.
4. **Can I measure quality automatically?** JIT without evaluation is a gamble.

My default advice: **start pre-planned, add agentic steps only where you need them.** It's much easier to loosen a structure than to tame chaos.

## Common mistakes

- **Using a full agent for a three-step process.** You pay in cost, speed, and surprises for flexibility you don't need.
- **Hard-coding a process that is truly open-ended.** You'll write a hundred `elif` branches and still miss cases.
- **No exit for a dynamic loop.** Always set a step limit and a "hand to a human" path.
- **No validation after the creative part.** Check the agent's output with code before anything irreversible happens.

## Your recap card

<figure class="video"><video src="/blog/ai-agents-03-aot-vs-jit-workflows/recap.mp4" poster="/blog/ai-agents-03-aot-vs-jit-workflows/recap.jpg" controls muted playsinline preload="none" aria-label="Workflow recap notes: pre-planned AOT vs dynamic JIT, why each behaves that way, and the hybrid pattern"></video><figcaption>Watch the recap card being drawn, or <a href="/blog/ai-agents-03-aot-vs-jit-workflows/recap.jpg" target="_blank" rel="noopener">open the full card</a> to save it.</figcaption></figure>

### What you learned

- AOT: your code decides the steps. Predictable, testable, rigid.
- JIT: the model decides the steps. Adaptable, creative, less predictable.
- The behavior comes from who makes the decisions: code is literal, models are probabilistic.
- Production systems mix both: a fixed skeleton with small agentic pockets and validation gates.

### Exercise

Take a process you know well (onboarding a new student, handling a refund). Draw it as boxes. Color the boxes where the input is messy and a human uses judgment: those are your candidates for agentic steps. Everything else stays as plain code.

**Next in the series:** your agent works great for ten users. What happens at ten thousand? The double trouble of scaling agents, in Part 4.
