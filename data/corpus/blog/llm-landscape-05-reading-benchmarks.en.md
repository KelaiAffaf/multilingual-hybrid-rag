---
title: "The LLM Landscape 05: Reading Benchmarks Without Being Fooled"
summary: What MMLU-Pro, GPQA, Humanity's Last Exam, ARC-AGI, SWE-bench, τ-bench, and LMArena actually measure, the five traps that make scores mislead, and four questions to ask before you believe a launch chart.
date: 2026-10-24
time: 11:20
series: The LLM Landscape
part: 5
tags: LLMs, Benchmarks, Evaluation, Leaderboards
cover: /blog/llm-landscape-05-reading-benchmarks/cover.jpg
---

> Part 5 of **The LLM Landscape**. [Part 4](/blog/llm-landscape-04-beyond-english) ended with your own test set. Now let's look at everyone else's.

## Every launch comes with a chart

A new model lands, and with it a chart of bars where the new bar is, surprise, the tallest. How much should you trust it?

Benchmarks are useful. They're clues, not verdicts. Each one measures one thing, under one setup. None of them measures your task.

![The benchmark map: knowledge, hard reasoning, coding, agents and tools, human preference, long context](/blog/llm-landscape-05-reading-benchmarks/map.svg)

## The benchmark map

### Knowledge

- **MMLU-Pro.** Multiple-choice questions across dozens of subjects, a harder version of the classic MMLU, which top models had saturated.
- **GPQA Diamond.** Graduate-level biology, chemistry, and physics questions written by experts to be "Google-proof".

### Hard reasoning

- **Humanity's Last Exam (HLE).** Thousands of expert-written questions across fields, designed to sit at the edge of what models can do.
- **ARC-AGI.** Visual puzzles where the rule must be inferred from a few examples. Each new version is built so memorization doesn't help.

### Coding

- **SWE-bench** (and its curated **Verified** subset, plus harder variants). Fix real issues from real GitHub repositories; the repository's tests decide.
- **Terminal-Bench.** Complete real tasks in a terminal: install, configure, debug.

### Agents and tools

- **τ-bench.** Customer-service style tasks with tools and policies. It popularized **pass^k**: do *all* k attempts succeed? An agent with 90% success per try passes 5 tries in a row only about 59% of the time.
- **BrowseComp.** Hard-to-find facts that require persistent web browsing.

### Human preference

- **LMArena** (formerly Chatbot Arena). People vote blind between two answers; votes become an Elo-style ranking. Great for overall feel, but voters tend to reward longer, more confident, nicely formatted answers, which is why the arena added style controls.

### Long context

- **Needle in a haystack.** Hide one fact in a huge document and ask for it. Most models now pass, so it's a weak signal.
- **RULER, MRCR, and similar.** Harder tests where the model must *use* many pieces spread across the context, not just find one.

## Why a score can mislead you

![Five traps: contamination, saturation, vendor harness, best of many, no price tag; four questions; and your own eval](/blog/llm-landscape-05-reading-benchmarks/traps.svg)

**1. Contamination.** Benchmark questions leak onto the web and into training data. The model may remember answers instead of solving problems. That's why newer benchmarks keep test sets private or refresh them.

**2. Saturation.** When every top model scores above 90%, a two-point difference is mostly noise.

**3. The vendor's harness.** Agent and coding scores depend heavily on the prompts, tools, retries, and time limits around the model. A vendor's custom harness can add many points. Your harness is different.

**4. Best of many.** One lucky run, or the best of several attempts, reported as "the score". Look for the number of runs and the spread.

**5. No price tag.** A score without cost and latency is half the story. A model that is 2 points better at 10 times the price is rarely the right choice.

## Four questions before you believe a chart

1. **Who ran it?** The vendor, or an independent group?
2. **Which harness?** Same prompts and tools for every model?
3. **How many runs?** One, or an average with error bars?
4. **At what cost?** Price and latency per task.

Independent evaluators (academic groups, Artificial Analysis, Epoch AI, and the benchmark maintainers' own leaderboards) are a useful second opinion.

## Then trust your own eval

The best benchmark is the one built from your product:

- **20 to 50 real tasks** with clear expected results.
- **Several runs per task**, because models are not deterministic.
- **Cost and latency** recorded next to quality.
- **Re-run on every change:** new model, new prompt, new tool.

It takes an afternoon to start, and it will make every future "should we switch to the new model?" question a 30-minute job instead of a week of debate.

## Common mistakes

- **Picking the leaderboard #1.** It may be slow, expensive, or weak in your language.
- **Comparing numbers from different setups.** Same harness or it's not a comparison.
- **Ignoring variance.** One run proves nothing.
- **Never re-testing.** Providers update models behind the same name. Your eval set catches it.

## Your recap card

![Recap card: reading benchmarks, knowledge, coding, agents, arena, traps, your own eval](/blog/llm-landscape-05-reading-benchmarks/recap.jpg)

### What you learned

- Each benchmark measures one thing: knowledge, reasoning, coding, agents, preference, long context.
- Contamination and saturation inflate or flatten scores.
- Agent and coding scores depend on the harness around the model.
- Ask: who ran it, which harness, how many runs, at what cost?
- Your own eval set of 20–50 real tasks beats any leaderboard for your decision.

### Exercise

Take the last model launch chart you saw. Answer the four questions for one benchmark on it. If you can't answer at least three, treat the chart as marketing, then run your own test set.

## Go deeper

I cover evals for agents in detail in [Agentic Patterns 06: Evaluate the Path, Then Ship](/blog/agentic-patterns-06-evaluate-and-ship), and you build a full eval suite in my course [AI Agents: Build and Evaluate](/courses/ai-agents-build-and-evaluate).

**Next in the series, the final part:** choosing the right model for your project, in four questions.
