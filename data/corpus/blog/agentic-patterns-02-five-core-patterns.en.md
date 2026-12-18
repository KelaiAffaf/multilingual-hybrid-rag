---
title: "Agentic Patterns 02: The Five Core Patterns Behind Most Real Agents"
summary: ReAct, plan-and-execute, reflection, routing, and supervisor-workers. What each one does, a short code skeleton, where it breaks, and when to reach for it.
date: 2026-10-16
time: 11:50
series: Agentic Design Patterns
part: 2
tags: AI Agents, Design Patterns, ReAct, Planning, Multi-Agent
cover: /blog/agentic-patterns-02-five-core-patterns/cover.jpg
---

> This series is a free taste of my course **[Agentic Design Patterns: From the Loop to Production](/courses/agentic-design-patterns)**. This post covers module 2, where in the course you build all five patterns on one support project, without a framework.

## Five recipes, one kitchen

I think of these five patterns the way I think of the basic recipes in a good cookbook: once you know a dough, a custard, and a sauce, every fancy dessert is a combination. Most production agents are one of these five, or two of them stirred together.

![The five core patterns: ReAct, plan and execute, reflection, routing, supervisor and workers](/blog/agentic-patterns-02-five-core-patterns/diagram.svg)

## 1. ReAct: reason, act, observe

**The idea.** The model alternates between thinking and acting. It decides on a tool call, your code runs it, the result goes back into the context, and the model thinks again. The name comes from the 2022 paper *ReAct: Synergizing Reasoning and Acting* (Yao et al.). Today, native tool calling in model APIs does most of the work.

**Why it works.** Reasoning alone can drift into confident nonsense. Each tool result brings the model back to real evidence.

```python
def run_tool(call):
    spec = TOOLS.get(call.name)
    if spec is None:
        return {"ok": False, "error": f"No tool named {call.name}. Pick one of {list(TOOLS)}."}
    try:
        args = spec.schema(**call.arguments)          # validate before running
        return {"ok": True, "data": spec.fn(**args.model_dump())}
    except Exception as e:                            # an error the model can fix
        return {"ok": False, "error": f"{type(e).__name__}: {e}"}
```

**Where it breaks.** The same call repeated forever (add a step limit and detect repeats), invented tools or arguments (validate, and send the error back), and giant tool results that flood the context (trim before appending).

**Reach for it when** the number of steps is small, unknown, and each result changes the next step.

## 2. Plan and execute

**The idea.** A planner turns a goal into a list of steps. An executor runs them in order. If a step fails, the planner revises the remaining plan.

**The key detail:** the plan is **data**, not a paragraph. Each step has an id, a tool, the steps it depends on, and a status.

```python
class Step(BaseModel):
    id: int
    action: str
    tool: str | None = None
    depends_on: list[int] = []
    status: Literal["pending", "running", "done", "failed"] = "pending"

plan = planner(goal, schema=Plan)
for step in plan.steps:
    result = executor(step, inputs=results_of(step.depends_on))  # a short ReAct loop
    if result.failed:
        plan = replanner(goal, plan, result)                     # revise what's left
```

**Where it breaks.** Fifteen steps for a three-step job, and vague steps like "research the topic". Ask for the smallest plan, and require each step to name a tool and a checkable output.

**Reach for it when** the shape of the work is knowable up front, or when you want to show the plan to a user before anything runs.

## 3. Reflection: draft, critique, fix

**The idea.** A generator writes a draft. A critic checks it against a rubric. If it fails, the draft and the specific issues go back for a revision. Repeat, with a hard cap.

**The secret ingredient is the critic.** The same model with the same prompt tends to approve its own work. Make the critic different: a separate prompt, a stronger model, or best of all, something deterministic. For code, the best critic is your test suite.

```python
draft = generate(task)
for attempt in range(3):
    failures = run_tests(draft)              # a critic that can't be flattered
    if not failures:
        return draft
    draft = generate(task, previous=draft, issues=failures)
return flag_for_review(draft)                # never loop forever
```

**Reach for it when** quality matters more than speed, and success can be checked.

## 4. Routing: classify, then specialize

**The idea.** A small, fast step classifies the request and sends it to a specialist: its own prompt, its own tools, maybe its own model. Low confidence goes to a clarifying question, never to a random guess.

```python
route = router(message, schema=Route)        # category + confidence
if route.category == "unclear" or route.confidence < 0.7:
    return ask_clarifying_question(message)
return SPECIALISTS[route.category](message, history)   # pass history, not only the last message
```

**Why I love it.** Routing is a quality tool *and* a cost tool. Easy requests go to a small model; only the hard categories pay for the big one.

**Reach for it when** your requests fall into distinct types and one giant prompt is getting worse with every new rule.

## 5. Supervisor and workers

**The idea.** A supervisor splits a big task, sends focused briefs to worker agents (often in parallel), and combines their outputs. Workers report to the supervisor, not to each other.

```python
briefs = supervisor(task, schema=Delegations)
results = await asyncio.gather(*[WORKERS[b.worker].run(b.brief) for b in briefs.items])
return synthesize(task, results)             # reconcile conflicts explicitly
```

**The warning label.** Multi-agent systems are hungry. Anthropic's engineering team reported that in their research system, agents used about 4 times the tokens of a chat, and multi-agent setups about 15 times. Use this pattern only when the subtasks are big, separable, and worth it. And ask workers to return **evidence** (sources, tool outputs), not only conclusions, so one worker's mistake doesn't become the supervisor's fact.

## Mixing them

Real systems combine patterns. A support agent might **route** first, run a **ReAct** loop inside the billing specialist, and add a **reflection** step before any reply that mentions money. Learn each recipe alone first, and the combinations will feel obvious.

## Common mistakes

- **Tools that throw.** Return structured errors so the model can recover.
- **A critic that's a cheerleader.** If it never fails anything, it's not a critic.
- **Routing on the last message only.** Pass the conversation.
- **Multi-agent for a small task.** Coordination tokens can cost more than the work.

## Your recap card

![Recap card: the five core patterns, ReAct, planning, reflection, routing, supervisor](/blog/agentic-patterns-02-five-core-patterns/recap.jpg)

### What you learned

- ReAct grounds each reasoning step in a real tool result.
- Plan-and-execute makes the plan a data structure you can inspect and revise.
- Reflection works only with a critic that can say no, ideally tests.
- Routing sends each request to a specialist, and saves money with smaller models.
- Supervisor-workers fans out work in parallel, at a real token cost.

### Exercise

Take the 12-line loop from [Part 1](/blog/agentic-patterns-01-workflow-or-agent). Add one pattern at a time: first a router in front, then a reflection step after. Log the steps, tokens, and pass rate on 10 test tasks after each change.

## Go deeper in the full course

In **module 2** of [Agentic Design Patterns](/courses/agentic-design-patterns), you build all five patterns on the same support project, with typed tools, a test-based critic, and traces for every run. You leave with a pattern starter repo you understand line by line.

**Next in the series:** six more patterns worth knowing, from prompt chains and voting to Reflexion and code as action. See you in Part 3.
