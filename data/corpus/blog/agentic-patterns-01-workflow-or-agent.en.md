---
title: "Agentic Patterns 01: Workflow or Agent? Climb the Autonomy Ladder Slowly"
summary: Before you pick a framework, pick a rung. Most problems are solved by a workflow, not an agent. Here's how to tell the difference, and the three questions I ask before building anything agentic.
date: 2026-10-16
time: 12:00
series: Agentic Design Patterns
part: 1
tags: AI Agents, Design Patterns, Workflows, Architecture
cover: /blog/agentic-patterns-01-workflow-or-agent/cover.jpg
---

> This series is a free taste of my course **[Agentic Design Patterns: From the Loop to Production](/courses/agentic-design-patterns)**. Each post covers one module. The course adds the full projects, code reviews, and an eval suite you keep.

## Agents are not a personality trait

Here's a confession over a very large coffee: the most common mistake I see in agent projects isn't a bug. It's a decision made on day one. Someone opens a framework, follows the "build your first agent" tutorial, and three weeks later they have a system that's slow, expensive, and impossible to explain.

The problem wasn't the code. It was the rung.

## The autonomy ladder

![The autonomy ladder from a single call to multi-agent, with three questions to ask before building an agent](/blog/agentic-patterns-01-workflow-or-agent/diagram.svg)

Every AI system sits somewhere on a ladder. Each rung up adds capability, and also cost, latency, and new ways to fail:

| Rung | Who decides the next step? | Example |
| --- | --- | --- |
| **Single call** | Nobody, there is one step | Summarize this email |
| **Prompt chain** | Your code, in a fixed order | Outline, then draft, then polish |
| **Workflow** | Your code, with branches | Classify a ticket, then use the matching prompt |
| **Agent** | The model, one step at a time | Research a question with search, read, and calculate tools |
| **Multi-agent** | A supervisor model, across several agents | A research team: researcher, analyst, writer |

Anthropic draws the line between the middle rungs in a helpful way: in a **workflow**, LLMs and tools follow code paths you wrote; in an **agent**, the model directs its own process and tool use. Both are useful. But most systems that work well in production are workflows with a few agentic pieces, not fully autonomous agents.

## What every agent really is

Strip away the frameworks and an agent is this loop:

```python
def run_agent(task, tools, max_steps=8):
    messages = [{"role": "user", "content": task}]
    for _ in range(max_steps):
        reply = llm(messages, tools=tools)
        messages.append(reply.message)
        if not reply.tool_calls:            # the model decided it's done
            return reply.text
        for call in reply.tool_calls:
            messages.append(run_tool(call))  # your code runs it, not the model
    return hand_to_human(messages)           # out of steps: stop politely
```

Twelve lines. Everything else in this series (planning, reflection, routing, guardrails, memory, evals) is a decision about what goes into those messages, which tools exist, and how the loop stops.

If you read my [AI Agents series](/blog/ai-agents-01-what-is-an-ai-agent), this is the same loop. Here we go one level up: which shape of system should you build around it?

## Three questions before you build an agent

I ask these before writing a single line. If any answer is "no", I build a workflow first.

1. **Can you define "done"?** If you can't say what a finished task looks like, the agent can't either. It will stop too early, or never.
2. **Can the agent check its own progress?** Tests that pass, a search that returns results, a total that adds up. Without a signal, the agent is guessing in a loop.
3. **Can you afford the worst run?** Picture the run where everything goes wrong: 40 steps, a wrong tool call, a confused user. Is that run cheap and harmless, or expensive and irreversible?

## Climb one rung at a time

The method that saves the most money is also the most boring:

1. **Measure the simple version.** Build the lowest rung that could possibly work, and test it on 20 real examples.
2. **Add one rung** only where the measurement says it fails.
3. **Re-run your evals.** Did quality go up enough to pay for the extra cost and latency?
4. **Keep it, or step back down.** Complexity is a cost you pay every day, in debugging, tokens, and on-call nights.

A tiny example: a support inbox. Say a single call drafts good replies for most emails, and your tests show the misses are billing questions and bug reports. You don't need an agent; you need a **router** and two specialized prompts. Only the bug reports need to look things up in logs, so only that branch becomes a small agent with two read-only tools. Three rungs, each one justified.

## Common mistakes

- **Starting at the top.** Multi-agent first, because the demo looked cool. Start at the bottom and earn every rung.
- **Calling a chain an agent.** If your code decides every step, that's a workflow. That's a compliment.
- **No exit.** Every loop needs a step limit and a polite way to hand over to a human.
- **Choosing a framework before a pattern.** The framework should implement your design, not choose it.

## Your recap card

![Recap card: workflow or agent, the autonomy ladder, three questions, climb with evals](/blog/agentic-patterns-01-workflow-or-agent/recap.jpg)

### What you learned

- Systems sit on a ladder: single call, chain, workflow, agent, multi-agent.
- In a workflow your code decides; in an agent the model decides.
- Ask three questions first: can you define done, can it check progress, can you afford the worst run?
- Climb one rung at a time, and only with evals that prove you need it.

### Exercise

Pick one AI feature you've built or want to build. Write it down at the lowest rung that could work. Then list the exact failure that would make you climb one rung. If you can't name the failure, stay where you are.

## Go deeper in the full course

In **module 1** of [Agentic Design Patterns](/courses/agentic-design-patterns), you build the same task three ways (a single call, a chain with gates, and a small agent) and measure cost, latency, and quality side by side. You leave with a decision checklist you can use in any design review.

**Next in the series:** the five core patterns behind most real agents, with code for each one. See you in Part 2. Bring a snack, it's a long one.
