---
title: "AI Agents 05: Double Trouble, Part 2: Monitoring Agents When Logs Aren't Enough"
summary: Your dashboards say everything is green, and the agent is still giving wrong answers. Monitoring agents means watching the machine and the mind at the same time.
date: 2026-10-15
time: 17:20
series: AI Agents, Explained Over Coffee
part: 5
tags: AI Agents, Observability, Monitoring, Evaluation, Tracing
cover: /blog/ai-agents-05-monitoring-ai-agents/cover.jpg
---

## All green, and still wrong

Here's a scene that happens in real teams.

The dashboard is perfect. CPU is calm, memory is fine, error rate is 0%, every request returns 200 OK. And a user writes: *"Your assistant told me the refund window is 90 days. It's 30."*

Nothing crashed. The agent confidently did the wrong thing. Your monitoring saw a healthy machine. It couldn't see a confused mind.

That's the second half of our double trouble. In [Part 4](/blog/ai-agents-04-scaling-ai-agents), we scaled agents outside and inside. Today we watch them, outside and inside.

![Monitoring agents in two layers: classic signals outside like latency, errors, and cost; agent signals inside like traces, tool calls, loops, and answer quality](/blog/ai-agents-05-monitoring-ai-agents/diagram.svg)

## Layer 1: the outside (classic monitoring)

Everything you'd monitor for any service still matters:

- **Latency:** how long a run takes. For agents, track the full run and each step.
- **Errors:** crashes, timeouts, failed tool calls, rate-limit errors from the model provider.
- **Throughput and queue length:** are jobs piling up?
- **Resources:** CPU, memory, and GPU if you host your own models.
- **Cost:** tokens per run and money per day. For agents, cost is a first-class metric, not an afterthought.

Keep your usual tools here: metrics, logs, alerts. They catch the machine problems.

## Layer 2: the inside (agent monitoring)

Here's what's new. An agent run is a little story: think, act, observe, many times. To debug it, you need to **see the story**, not only the ending.

**1. Traces.** A trace records every step of one run: each model call (input, output, tokens, latency), each tool call (arguments, result, duration), and how they nest. It's like reading an agent's diary.

```python
from contextlib import contextmanager
import time, uuid

@contextmanager
def span(trace, name, **attrs):
    start = time.time()
    record = {"id": str(uuid.uuid4()), "name": name, **attrs}
    try:
        yield record
    finally:
        record["ms"] = round((time.time() - start) * 1000)
        trace.append(record)

# inside the agent loop
with span(trace, "tool_call", tool=decision.tool_name, args=decision.arguments) as s:
    s["result_preview"] = str(tool(**decision.arguments))[:200]
```

In practice, use a tracing tool instead of writing your own: OpenTelemetry has semantic conventions for generative AI, and tools like Langfuse, LangSmith, or Arize Phoenix show traces as readable timelines.

**2. Behavior signals.** Count things that reveal confusion:

- Steps per run (a sudden rise means the agent is struggling)
- The same tool called with the same arguments again and again (a loop)
- Tool errors the agent ignored
- Runs that hit the step limit
- How often the agent hands off to a human

**3. Quality.** The hardest and most important one. Was the answer **right**?

- **Offline evals:** before each release, run a fixed set of test questions with known good answers and score them.
- **Online checks:** sample live runs and score them, with simple rules (did it cite a source? is the JSON valid?) or with a second model acting as a judge.
- **User feedback:** thumbs up and down, linked to the trace, so a complaint takes you straight to the exact steps.

**4. Versions.** Log which prompt version, model, and tool set produced each run. When quality drops on Tuesday, you want to see that a prompt changed on Monday.

## Why it's "double" trouble, again

The two layers explain each other. You need both to answer real questions:

| You notice | Outside view | Inside view |
| --- | --- | --- |
| Runs are slow | Latency up | One tool times out and the agent retries 4 times |
| Costs doubled | Tokens per day up | A new prompt makes the agent re-read documents every step |
| Users complain | Nothing! All green | Answers stopped citing the refund policy after a model update |

That last row is the one to remember. **Some failures only exist on the inside.**

## A starter monitoring setup

You don't need everything on day one. Here's the order I'd follow:

1. **Trace every run.** Model calls, tool calls, tokens, latency, all linked by a run ID.
2. **Track four numbers:** cost per run, steps per run, error rate, step-limit hits.
3. **Build a small eval set:** 30 real questions with good answers. Run it before every change.
4. **Add feedback:** a thumbs up or down, saved with the trace ID.
5. **Alert on behavior,** not only on errors: steps per run up 50%, cost per run doubled.

## A note on privacy

Traces contain everything: user questions, documents, tool results. Treat them like production data. Mask personal information, limit who can read traces, and set a retention period. Monitoring shouldn't become the place where data leaks.

## Common mistakes

- **Only monitoring the machine.** Green dashboards, wrong answers.
- **Logging the final answer only.** You can't debug a story from its last page.
- **No eval set.** Every prompt change becomes a guess.
- **Not logging versions.** You'll never know which change broke quality.
- **Storing raw personal data in traces forever.**

## Your recap card

<figure class="video"><video src="/blog/ai-agents-05-monitoring-ai-agents/recap.mp4" poster="/blog/ai-agents-05-monitoring-ai-agents/recap.jpg" controls muted playsinline preload="none" aria-label="Monitoring recap notes: outside metrics, inside traces, behavior signals, quality evals, and versions"></video><figcaption>Watch the recap card being drawn, or <a href="/blog/ai-agents-05-monitoring-ai-agents/recap.jpg" target="_blank" rel="noopener">open the full card</a> to save it.</figcaption></figure>

### What you learned

- Agent monitoring has two layers: the machine (latency, errors, cost) and the mind (traces, behavior, quality).
- Traces show every model and tool call of a run, like an agent's diary.
- Watch behavior signals: steps per run, repeated calls, step-limit hits, handoffs.
- Quality needs evals: offline before release, online on samples, plus user feedback.
- Log versions, and protect the personal data inside your traces.

### Exercise

Add a run ID and a simple trace (step name, tool, tokens, milliseconds) to an agent you've built. Run it ten times on the same question. Do all ten runs take the same path? If not, you've just seen why the inside layer matters.

**Next in the series:** skills, the neat trick that gives agents expertise without stuffing their context. How to write `SKILL.md` files that are safe, small, and smart, in Part 6.
