---
title: "Agentic Patterns 03: Chains, Votes, Critics, and Code: Six More Patterns Worth Knowing"
summary: Prompt chaining, parallel voting, evaluator-optimizer, ReWOO, Reflexion, and code as action. What each one buys you, what it costs, and a picker to choose the cheapest one that works.
date: 2026-10-16
time: 11:40
series: Agentic Design Patterns
part: 3
tags: AI Agents, Design Patterns, Reasoning, Workflows
cover: /blog/agentic-patterns-03-six-more-patterns/cover.jpg
---

> This series is a free taste of my course **[Agentic Design Patterns: From the Loop to Production](/courses/agentic-design-patterns)**. This post covers module 3. In the course, you implement each pattern and compare them on the same tasks.

## The spice rack

The five core patterns from [Part 2](/blog/agentic-patterns-02-five-core-patterns) are your basic recipes. These six are the spice rack: small additions that fix a specific problem. Use the right one and the dish sings. Use all of them at once and nobody can taste anything anymore.

## Start from the problem

![A pattern picker that maps common problems to the cheapest pattern that solves them](/blog/agentic-patterns-03-six-more-patterns/diagram.svg)

The picker above reads top to bottom: name your problem, then take the cheapest pattern that solves it. Now, the spice rack.

## 1. Prompt chaining with gates

A fixed sequence of calls where each output feeds the next, with a **gate** in code between steps.

```python
outline = llm(OUTLINE, topic)
assert 4 <= len(outline.sections) <= 6, "gate: outline shape"
drafts = [llm(DRAFT, section) for section in outline.sections]
assert all(cites_a_source(d) for d in drafts), "gate: every section cites"
return llm(POLISH, "\n".join(drafts))
```

**Buys you:** each call has one easy job, so quality goes up. **Costs you:** latency, since steps run one after another. **Use it when** you can write the steps down. This is also the [pre-planned workflow](/blog/ai-agents-03-aot-vs-jit-workflows) from my AI Agents series.

## 2. Parallelization: sectioning and voting

Two flavors of "do several things at once":

- **Sectioning:** split a task into independent parts and run them together. Five policy checks, five parallel calls, each focused on one rule.
- **Voting:** run the same task several times and combine. Majority vote for a classification, or a judge picking the best of three drafts.

```python
votes = await asyncio.gather(*[classify(ticket) for _ in range(3)])
label = Counter(votes).most_common(1)[0][0]
```

**Buys you:** less variance on decisions that matter. **Costs you:** n times the tokens. Save it for the decisions where a wrong answer hurts.

## 3. Evaluator-optimizer

This is reflection with a dedicated evaluator, and the name you'll hear in architecture reviews. One model generates, another scores against a clear rubric, repeat until it passes. It shines when iteration measurably improves the output: translations, search queries, structured documents with hard rules.

The rule I never break: **the rubric is written down, numbered, and short.** An evaluator with a vague rubric invents its own taste.

## 4. ReWOO: plan every tool call up front

ReWOO (*Reasoning WithOut Observation*, Xu et al., 2023) pushes planning to the limit. The planner writes the whole plan, including every tool call, with placeholders for results. A worker runs the tools without asking the model again. A solver combines the evidence at the end.

```text
Plan:  #E1 = search("2025 revenue of company X")
       #E2 = search("2025 revenue of company Y")
       #E3 = calculator("#E1 - #E2")
Solve: answer using #E1, #E2, #E3
```

**Buys you:** far fewer tokens, because the model doesn't re-read a growing history at each step. **Costs you:** if a tool returns something surprising, nothing adapts. **Use it when** the tool sequence is predictable and you run it at scale.

## 5. Reflexion: learn from your misses

Reflexion (Shinn et al., 2023) adds memory to reflection. After a failed attempt, the agent writes a short note to itself on what went wrong. The next attempt starts with those notes in context.

```python
lessons = []
for attempt in range(3):
    answer = solve(task, lessons=lessons)
    result = run_tests(answer)
    if result.ok:
        return answer
    lessons.append(llm(f"In one sentence, why did this fail? {result.errors}"))
```

It's like notes in a book's margins: the second reading is better because of what you scribbled during the first. It works best with a clear signal of success, like tests passing.

## 6. Code as action

Instead of one JSON tool call per step, the agent **writes a program** that calls tools, loops, and computes, then runs it in a sandbox. The research version is *CodeAct* (Wang et al., 2024), and it's the idea behind most coding and data-analysis agents. One script can replace ten loop iterations.

**The non-negotiable:** a real sandbox. No secrets inside, limited network, CPU and memory limits, a timeout, and errors sent back to the model so it can fix its own code.

## What about tree search?

Tree of Thoughts and agent tree search explore several candidate steps and backtrack from dead ends. They can be brilliant when one wrong step is very expensive and the options are few. They also multiply your model calls. I teach them in the course, but in production I reach for them last.

## Common mistakes

- **Voting on everything.** Triple the cost for decisions nobody would notice.
- **ReWOO on a moving target.** If tools surprise you often, you need ReAct.
- **Reflexion without a real signal.** Notes about guesses are just more guesses.
- **Code execution on your laptop "for now".** Sandbox from day one.

## Your recap card

![Recap card: six more patterns, chaining, voting, evaluator, ReWOO, Reflexion, CodeAct](/blog/agentic-patterns-03-six-more-patterns/recap.jpg)

### What you learned

- Chains with gates turn one hard call into several easy ones.
- Voting buys reliability with compute, for the decisions that matter.
- An evaluator needs a short, numbered rubric.
- ReWOO saves tokens on predictable tool sequences, Reflexion learns across attempts.
- Code as action is powerful, and needs a real sandbox.

### Exercise

Take a classification your app already makes. Run it 3 times per input on 30 examples and compare single-call accuracy with majority-vote accuracy. Is the improvement worth 3 times the cost? Write down your answer, with the numbers.

## Go deeper in the full course

In **module 3** of [Agentic Design Patterns](/courses/agentic-design-patterns), you implement these six patterns, run them on the same tasks, and fill in your own pattern picker with real cost and quality numbers.

**Next in the series:** keeping the loop inside the lines, with guardrails, human approval, and budgets. See you in Part 4.
