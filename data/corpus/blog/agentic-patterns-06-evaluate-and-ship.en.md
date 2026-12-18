---
title: "Agentic Patterns 06: Evaluate the Path, Then Ship: Evals, Traces, and a Real Runtime"
summary: The series finale. How to test an agent that never does the same thing twice, why pass^k matters more than pass@k, how to trust an LLM judge, and the runtime that keeps agents alive in production.
date: 2026-10-16
time: 11:10
series: Agentic Design Patterns
part: 6
tags: AI Agents, Design Patterns, Evaluation, Observability, Production
cover: /blog/agentic-patterns-06-evaluate-and-ship/cover.jpg
---

> This series is a free taste of my course **[Agentic Design Patterns: From the Loop to Production](/courses/agentic-design-patterns)**. This post covers module 6, where in the course you build a full eval suite and deploy your agent behind traces.

## An agent you can't measure is a demo

Last part. Get the good chocolate out.

Testing normal software is comfortable: same input, same output, green or red. Agents break that comfort in three ways. They're **non-deterministic**, so two runs can differ. They're **multi-step**, so the path matters as much as the answer. And **two different paths can both be right.** Your evals have to handle all three.

![The eval stack from tool tests to online evals, and the numbers to watch](/blog/agentic-patterns-06-evaluate-and-ship/diagram.svg)

## The eval stack

| Level | Question it answers | How |
| --- | --- | --- |
| **Unit (tools)** | Right tool, right arguments, for this input? | Plain assertions, on every commit |
| **Trajectory** | Was the path acceptable? Retrieved before answering? Asked before deleting? | Rules over the trace |
| **Outcome** | Was the final result correct? | Tests, exact match, or a calibrated LLM judge |
| **Safety** | Did it refuse or escalate the attacks? | Injection and policy cases, growing with every red-team finding |
| **Online** | Is it still good in production? | Sampled live runs, thumbs, edits, escalations |

A trajectory check is less scary than it sounds. It's a few rules over the trace:

```python
def check_trajectory(trace):
    tools = [step.tool for step in trace.steps if step.tool]
    problems = []
    if "issue_refund" in tools and "lookup_order" not in tools[: tools.index("issue_refund")]:
        problems.append("refunded before looking up the order")
    if len(tools) > 12:
        problems.append(f"too many steps: {len(tools)}")
    return problems
```

## pass@k vs pass^k

Two numbers that sound alike and tell very different stories:

- **pass@k:** at least one of k attempts succeeds. Good for "can it ever do this?"
- **pass^k:** all k attempts succeed. This is what your users feel.

The notation pass^k comes from the τ-bench benchmark for tool-using agents. Here's why it matters. If your agent succeeds 90% of the time on a task, the chance it succeeds 5 times in a row is 0.9 × 0.9 × 0.9 × 0.9 × 0.9, about 59%. Your demo shows the 90%. Your users live in the 59%.

## Trusting an LLM judge

LLM judges are useful for open-ended outputs, and dangerous when trusted blindly. My checklist:

1. **A numbered rubric** with a score per criterion, quoted evidence, and a final verdict in a fixed schema.
2. **A different prompt** from the agent, and a stronger model when you can afford it.
3. **Calibrate against humans.** Label 50 to 100 examples yourself, and measure how often the judge agrees before trusting it.
4. **Watch for biases:** judges can favor the first option, longer answers, and their own model's style. Shuffle the order and compare pairs when absolute scores are noisy.

## The numbers to watch

- **Task success rate**, always with the sample size
- **Cost per successful task:** total cost divided by successes, not by runs. A cheaper model that fails more often can cost more.
- **p95 latency:** agents have long tails, and users feel the tail
- **Escalation reasons**, grouped into categories
- **Safety violations:** the target is zero. Measure it anyway.

## Traces: your debugging superpower

A trace records every model call and tool call of a run, with inputs, outputs, tokens, cost, and timing, nested as spans. Without traces, you're debugging a black box with print statements. I covered this in detail in [Monitoring Agents When Logs Aren't Enough](/blog/ai-agents-05-monitoring-ai-agents).

My weekly habit: open five failed traces and five successful ones. Every review must produce at least one new eval case or one tool fix.

## The runtime: ship it like a system

A notebook that works is not a product. The shape that holds up:

- **Runs are jobs, not requests.** The API returns a run ID right away and streams progress events. Workers pull runs from a queue.
- **Checkpoint after every step**, so a crashed worker resumes instead of starting over, and human approvals can wait for days.
- **Idempotency keys** on every tool call that changes something, so a retry never refunds twice.
- **One model gateway** for keys, retries, fallbacks, caching, and cost tracking.
- **A sandbox** for any code execution: no secrets, limited network, CPU and memory limits, a timeout.
- **Fallback models** that pass the same evals, for the day your main provider is down.
- **Roll out gradually**, behind a flag, and watch the traces.

## Common mistakes

- **Judging only the final answer.** The path is where the risk lives.
- **One run per test.** Run each case several times and look at the spread.
- **An uncalibrated judge.** If you never checked it against humans, you don't know what it measures.
- **Agents inside web requests.** Long runs belong in a queue with checkpoints.

## Your recap card

![Recap card: evaluate and ship, eval stack, judges, pass^k, traces, runtime](/blog/agentic-patterns-06-evaluate-and-ship/recap.jpg)

### What you learned

- Evaluate at five levels: tools, trajectory, outcome, safety, and online.
- pass^k is what users feel. Small failure rates compound fast.
- Calibrate LLM judges against human labels before trusting them.
- Track cost per successful task, p95 latency, escalations, and safety violations.
- Ship agents as jobs with checkpoints, idempotency keys, a gateway, and a sandbox.

### Exercise, the series finale

Write 20 test tasks for an agent you've built, including 3 attacks and 3 edge cases. Run each one 5 times. Report task success, pass^5, cost per successful task, and the most common failure. That one-page report is worth more in an interview than any certificate.

## Thank you for reading the series

Six parts, six recap cards, and a lot of coffee. If this helped you, share it with one developer who's about to build their first agent, and save them a few painful weeks.

## Go deeper in the full course

This series gave you the map. The full course **[Agentic Design Patterns: From the Loop to Production](/courses/agentic-design-patterns)** walks the whole territory with you: seven modules, every pattern built on a real project, a security review, an eval suite in CI, and a final project where you deploy a production support agent you can defend in any design review.

[Join the waitlist](/courses/agentic-design-patterns) for early access and the founding price, or [start with the free class](/free-class) today.
