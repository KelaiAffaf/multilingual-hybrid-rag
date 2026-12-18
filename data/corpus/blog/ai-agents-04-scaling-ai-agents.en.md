---
title: "AI Agents 04: Double Trouble, Part 1: Scaling Agents Outside and Inside"
summary: Scaling an agent means solving two problems at once. Outside, the usual infrastructure questions. Inside, a context window, a toolbox, and a loop that all grow with the task.
date: 2026-10-15
time: 17:30
series: AI Agents, Explained Over Coffee
part: 4
tags: AI Agents, Scaling, Infrastructure, Context Engineering
cover: /blog/ai-agents-04-scaling-ai-agents/cover.jpg
---

## From ten users to ten thousand

Your agent works beautifully in the demo. Ten users love it. Then a school signs up, and suddenly it's ten thousand students on a Sunday night before an exam.

With a normal web app, scaling is a well-known story: more servers, a load balancer, a cache. With agents, you face **double trouble**: the same infrastructure story **outside**, plus a second, newer story **inside** each agent run.

Let's take them one at a time. Coffee ready?

![Scaling agents means two kinds of growth: outside, requests, rate limits, and long tasks; inside, context, tools, and steps](/blog/ai-agents-04-scaling-ai-agents/diagram.svg)

## Trouble 1: the outside (infrastructure)

This part looks familiar, with a few agent twists.

**1. Requests take long.** A normal API call takes milliseconds. An agent run can take 30 seconds, or 10 minutes. Holding an HTTP connection open that long doesn't scale.

*Fix:* make agent runs **asynchronous**. Accept the request, put a job in a queue, return a job ID, and let workers process it. The user gets updates by streaming or polling.

```python
@app.post("/ask")
def ask(question: str):
    job_id = queue.enqueue(run_agent_job, question)   # returns immediately
    return {"job_id": job_id, "status": "queued"}
```

**2. Model APIs have rate limits.** Your provider caps requests and tokens per minute. Ten thousand students hit that cap fast.

*Fix:* control concurrency per worker, retry with backoff on rate-limit errors, and spread load across model tiers (a small fast model for simple steps, a bigger one only where needed).

**3. Costs grow with every step.** One user request can mean 15 model calls. Multiply by ten thousand.

*Fix:* set a token and step budget per run, cache repeated work (same question, same documents), and route easy requests to cheaper models.

**4. Runs crash halfway.** A worker restarts during step 9 of 12. Do you start over?

*Fix:* save the agent's state after each step (checkpointing), so a run can resume. And make tools **idempotent** where possible, so retrying "create ticket" doesn't create two tickets.

**5. Workers should stay stateless.** Keep conversation state in a database or cache, not in a worker's memory, so you can add or remove workers freely.

## Trouble 2: the inside (the agent's own workspace)

This is the new part, and it's sneaky, because it can break even with a single user.

Remember the desk from [Part 1](/blog/ai-agents-01-what-is-an-ai-agent)? The context window is the agent's desk space. Inside one run, three things grow:

**1. The context grows with every step.** Each tool result lands on the desk. After 20 steps with long documents, the desk overflows. Even before it overflows, models get worse at finding what matters in a crowded context.

*Fix:* keep the desk tidy. Summarize old steps, store big results outside the context and keep only a short reference, and retrieve details only when needed.

**2. The toolbox grows.** Five tools is easy. Eighty tools, each with a long description, eat context and confuse the model about which one to pick.

*Fix:* load tools on demand. Group them, expose a small default set, and let the agent search for or unlock specialized tools when a task needs them. (Agent Skills, coming in Part 6, use this idea beautifully.)

**3. The loop grows.** Bigger tasks need more steps, and every step is a new chance to drift. Errors compound: a small misunderstanding at step 3 becomes a wrong answer at step 30.

*Fix:* split big tasks. A lead agent plans and delegates pieces to **subagents**, each with its own fresh, focused context. They return short summaries, not their whole messy desk.

```python
def research_report(topic: str) -> str:
    plan = llm(f"Split this research into 3 independent questions: {topic}")
    findings = [run_subagent(q, max_steps=8) for q in plan.questions]  # each starts with a clean desk
    return llm(f"Write the report from these summaries:\n{findings}")
```

It's how a good study group works: everyone reads one chapter, then shares a one-page summary. Nobody reads the whole book alone the night before.

## Why it's "double" trouble

The two kinds of scaling **pull on each other**:

- Subagents fix the inside (clean context), but multiply model calls outside (more cost, more rate-limit pressure).
- Summarizing context saves tokens inside, but adds extra model calls.
- A bigger model handles a messy context better, but is slower and pricier outside.

There's no free lunch, only trade-offs you choose on purpose. That's why you need numbers, which is exactly what Part 5 is about.

## A practical checklist

**Outside**
- [ ] Agent runs are async jobs with a queue
- [ ] Concurrency limits and retries with backoff
- [ ] Token and step budgets per run
- [ ] State saved after each step, tools safe to retry
- [ ] Cheaper models for easy steps

**Inside**
- [ ] Old steps summarized, big results stored outside the context
- [ ] Tools loaded on demand, not all at once
- [ ] Big tasks split across subagents with clean contexts
- [ ] A step limit and a human fallback

## Your recap card

<figure class="video"><video src="/blog/ai-agents-04-scaling-ai-agents/recap.mp4" poster="/blog/ai-agents-04-scaling-ai-agents/recap.jpg" controls muted playsinline preload="none" aria-label="Scaling recap notes: outside scaling with queues, rate limits, budgets, and checkpoints; inside scaling with context, tools, and subagents"></video><figcaption>Watch the recap card being drawn, or <a href="/blog/ai-agents-04-scaling-ai-agents/recap.jpg" target="_blank" rel="noopener">open the full card</a> to save it.</figcaption></figure>

### What you learned

- Scaling agents is double trouble: infrastructure outside, context and loops inside.
- Outside: async jobs, rate-limit handling, budgets, checkpoints, stateless workers.
- Inside: tidy context, tools on demand, subagents for big tasks.
- The two sides trade off against each other, so measure before you optimize.

### Exercise

Take any agent you've built (even the tiny one from Part 1). Log the context size after each step for five runs. Where does it grow fastest? That's your first thing to summarize or move outside the context.

**Next in the series:** you can't fix what you can't see. Monitoring agents, where CPU graphs are only half the story, in Part 5.
