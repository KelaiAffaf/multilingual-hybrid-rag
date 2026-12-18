---
title: "20 Agentic Engineering Concepts Every AI Engineer Should Know"
summary: The map behind every reliable AI agent. Twenty concepts in five families, from the agent loop and tool calling to context, coordination, safety, and production, each with a diagram and one rule you can apply this week.
date: 2026-10-23
time: 09:00
tags: AI Agents, Agentic Engineering, Architecture, Production, Career
cover: /blog/agentic-engineering-20-concepts/cover.jpg
---

> Want to build all of this, step by step? My course **[Agentic Design Patterns: From the Loop to Production](/courses/agentic-design-patterns)** turns this map into seven hands-on modules.

## Prompting got you a demo. Engineering gets you a product.

Calling a model is easy. Making an agent that does the right thing on Monday morning, with real users, real tools, and a real bill, is a different job. That job now has a name: **agentic engineering**.

The vocabulary moves fast, and every framework renames the same ideas. So here is the map I use. Twenty concepts, grouped in five families. Each one gets a plain definition, why it matters, and one rule you can apply this week.

Grab a coffee. There are six pictures ahead.

![The 20 agentic engineering concepts in five families: the agent core, context and memory, coordination, control and safety, production](/blog/agentic-engineering-20-concepts/map.svg)

## Family 1: The agent core

This is the engine: the loop, the hands, the contract, and the know-how.

![The agent core: the loop with tool calls, skills loaded on demand, and structured outputs validated against a schema](/blog/agentic-engineering-20-concepts/core.svg)

### 1. The agent loop

**What it is.** The model reads the goal and the context, decides on an action, your code runs that action, and the result goes back into the context. Repeat until the goal is met or a limit is hit. This is the ReAct pattern (Yao et al., 2022): reason, act, observe.

**Why it matters.** Every agent framework is this loop with extra parts. Once you can write it in about a dozen lines, no framework is magic anymore.

**Your rule.** Every loop has a step limit and a clear way to stop. An agent without an exit is a bill without a ceiling.

### 2. Tool calling

**What it is.** You describe tools to the model (a name, a description, a JSON schema for the arguments). The model answers with a structured request to call one. **Your code** executes the call, never the model.

**Why it matters.** Tools are how an agent touches the world: search, databases, email, code. Most "the agent is dumb" bugs are really "the tool description is vague" bugs.

**Your rule.** Validate arguments before you run anything, and return errors the model can act on: `"No order 4471. Did you mean 4417?"` beats a stack trace.

### 3. Structured outputs

**What it is.** The model returns data in a fixed shape (JSON that matches a schema) instead of free prose. Your code validates it with a library like Pydantic or JSON Schema. Many APIs also offer a native structured mode that constrains the output.

**Why it matters.** The rest of your system is code, and code needs predictable inputs. A schema turns "the model said something" into "the model returned an `Invoice` with these seven fields".

**Your rule.** Validate, then trust. On failure, retry once with the validation error, then fail loudly.

### 4. Agent skills

**What it is.** Packaged know-how the agent loads only when it needs it: a folder with a `SKILL.md` (instructions), plus scripts and reference files. Only a short index (name + when to use it) stays in the context all the time.

**Why it matters.** You can give an agent fifty procedures without stuffing fifty pages into every prompt. I covered this in [Agent Skills](/blog/ai-agents-06-agent-skills).

**Your rule.** If you paste the same instructions into prompts more than twice, it's a skill.

## Family 2: Context and memory

The model only knows what is in front of it at this step. This family decides what that is.

![Context engineering as a budgeted window, compaction of long runs, three kinds of memory, and agentic RAG as a graded loop](/blog/agentic-engineering-20-concepts/context.svg)

### 5. Context engineering

**What it is.** Choosing what goes into the [context window](/glossary/context-window) at each step: system prompt, skill index, memory notes, retrieved documents, recent turns, tool results. And what stays out.

**Why it matters.** Most agent quality problems are context problems in disguise. Too little and the model guesses. Too much and the important line drowns, and you pay for every token.

**Your rule.** Treat the window as a budget, and always leave free space for the next tool result.

### 6. Context compaction

**What it is.** When a long run fills the window, replace old turns with a short summary and keep the recent turns intact.

**Why it matters.** Long-running agents die by their own history. A good summary keeps them alive for hundreds of steps.

**Your rule.** A summary keeps the goal, decisions and their reasons, open questions, and **exact IDs** (order numbers, file paths, names). Keep the full log in storage so the agent can look an old detail up.

### 7. Memory

**What it is.** What the agent keeps between sessions. Three useful kinds: **episodic** (what happened before), **semantic** (facts, preferences, documents), and **procedural** (how to do things, often prompts and skills).

**Why it matters.** Memory turns a clever demo into something people come back to.

**Your rule.** Most memory bugs are write bugs. Save on purpose with an explicit rule, never "everything", and let users see and edit what the agent remembers.

### 8. Agentic RAG

**What it is.** [RAG](/glossary/rag) where retrieval is a loop the agent controls: rewrite the question, search the right source, **grade** the results, retry if they are weak, and check that every claim traces back to a passage.

**Why it matters.** Classic RAG retrieves once and answers anyway, even when the passages are useless. That is where confident wrong answers come from.

**Your rule.** Add a "not found" answer. "I couldn't find this, here is where I looked" beats a confident wrong answer every time.

## Family 3: Coordination

Who decides the next step: your code, one model, or a team of models?

![The autonomy ladder from single call to multi-agent, planning with re-planning, supervisor and workers, and the MCP and A2A protocols](/blog/agentic-engineering-20-concepts/coordination.svg)

### 9. Workflow vs agent

**What it is.** In a **workflow**, your code decides the steps and the model fills them in. In an **agent**, the model decides the next step. Between them sits a ladder: single call, workflow, agent, multi-agent. See the [glossary entry](/glossary/workflow-vs-agent).

**Why it matters.** Every rung up adds capability, but also cost, latency, and risk. Many "agents" in production are workflows, and that is a compliment.

**Your rule.** Start at the lowest rung that could work, and climb only when an eval proves you need to. I wrote a whole post on this: [Workflow or Agent?](/blog/agentic-patterns-01-workflow-or-agent)

### 10. Planning

**What it is.** A planner turns a goal into a list of steps, an executor runs them, and a re-planner revises the rest when a step fails.

**Why it matters.** Planning makes long tasks visible and checkable. You can show the plan to the user before anything runs.

**Your rule.** The plan is **data**, not a paragraph: each step has an ID, a tool, its dependencies, and a status.

### 11. Multi-agent orchestration

**What it is.** A supervisor splits a big task, sends focused briefs to worker agents (often in parallel), and combines their results.

**Why it matters.** It helps when subtasks are big and separable. It is also expensive: Anthropic's engineering team reported that its multi-agent research system used about 15 times the tokens of a chat.

**Your rule.** Ask workers for **evidence** (sources, tool results), not only conclusions, so one worker's mistake doesn't become the supervisor's fact.

### 12. Agent protocols: MCP and A2A

**What it is.** [MCP](/glossary/mcp) (Model Context Protocol) is a standard way to connect an agent to tools and data. [A2A](/glossary/a2a) (Agent2Agent) is a standard way for agents to talk to other agents.

**Why it matters.** Write a tool server once, and any compatible agent can use it. I compared the options in [MCP, A2A, ACP, and APIs](/blog/ai-agents-02-mcp-a2a-acp-apis).

**Your rule.** A protocol is a door, not a lock. Every MCP server you plug in is code you trust with your agent's permissions. Review it like a dependency.

## Family 4: Control and safety

An agent with tools can do real damage. This family keeps the loop inside the lines.

![Guardrails at input, action and output, a human-in-the-loop checkpoint, a sandbox with least privilege, and the lethal trifecta](/blog/agentic-engineering-20-concepts/safety.svg)

### 13. Guardrails

**What it is.** [Checks](/glossary/guardrails) at three points: on the **input** (injection attempts, personal data, off-topic), on every **action** (permissions, allowlists, limits), and on the **output** (policy, format, grounding).

**Why it matters.** Writing "never delete customer data" in a prompt feels safe. It isn't. The model follows instructions most of the time, which is lovely for writing and terrible for permissions.

**Your rule.** Rules live in code, not in the prompt. The prompt explains, the code enforces.

### 14. Human in the loop

**What it is.** For irreversible actions (paying, deleting, emailing customers), the agent proposes, your code saves a checkpoint, a person approves, edits, or rejects, and the run resumes.

**Why it matters.** It lets you ship agents into real workflows before you fully trust them, then relax approvals one action type at a time as your traces earn it.

**Your rule.** Build the pause as an **interrupt, not a wait**: save state with a run ID and resume hours or days later. Nothing sits waiting in memory.

### 15. Prompt injection and the lethal trifecta

**What it is.** [Prompt injection](/glossary/prompt-injection) is text hidden in content the agent reads (a web page, a document, an email) that tries to give it new instructions. Simon Willison named the dangerous combination the **lethal trifecta**: access to private data, exposure to untrusted content, and a way to send data out.

**Why it matters.** With all three, one hidden sentence can make an agent read something private and send it away. I showed how easy that is in [I Tricked My Own AI Agent](/blog/i-tricked-my-own-ai-agent).

**Your rule.** Any two, never all three. Remove one leg by design: split the agent in two, or put a human on the way out.

### 16. Sandboxing and least privilege

**What it is.** Run agent-written code in an isolated container with no secrets, an allowlisted network, and CPU, memory, and time caps. Give each tool and each agent only the permissions its job needs.

**Why it matters.** Code-writing agents are useful exactly because they run code. That same code can be wrong, or steered by an injection.

**Your rule.** Sandbox from day one. "Just on my laptop for now" is how secrets leak.

## Family 5: Production

The difference between a demo and a product is what happens on the hundredth run.

![The eval stack and pass^k, a trace with nested spans, durable execution with checkpoints, and the harness engineering loop](/blog/agentic-engineering-20-concepts/production.svg)

### 17. Evals

**What it is.** [Tests](/glossary/evals) for agents at several levels: **tools** (right call, right arguments), **trajectory** (was the path acceptable?), **outcome** (was the result correct?), and **online** (is it still good in production?).

**Why it matters.** Agents are non-deterministic and multi-step, so "it worked when I tried it" means very little. Watch **pass^k** (all k tries succeed), a notation from the τ-bench benchmark: an agent that succeeds 90% of the time succeeds 5 times in a row only about 59% of the time. Your users live in the 59%.

**Your rule.** No eval set, no progress. Start with 20 real tasks, run each several times, and turn every production failure into a new case.

### 18. Tracing and observability

**What it is.** A [trace](/glossary/tracing) records every model call and tool call in a run, with inputs, outputs, tokens, cost, and timing, nested as spans.

**Why it matters.** Without traces, you are debugging a black box with print statements. More in [Monitoring Agents When Logs Aren't Enough](/blog/ai-agents-05-monitoring-ai-agents).

**Your rule.** Read five failed traces and five good ones every week. Each review should produce a new eval case or a tool fix.

### 19. Durable execution

**What it is.** Agent runs are **jobs**, not web requests. A queue hands steps to workers, the state is checkpointed after each step, and a crashed run resumes instead of starting over.

**Why it matters.** Real runs take minutes, call slow tools, and wait for humans. A request timeout should never cost you a half-finished refund.

**Your rule.** Put an idempotency key on every tool call that changes something, so a retry never pays twice.

### 20. Harness engineering

**What it is.** The [harness](/glossary/agent-harness) is everything around the model: prompts, tools, context management, memory, skills, guardrails, orchestration. Harness engineering means improving that system with evidence, while the model stays the same.

**Why it matters.** Put the same model in two harnesses and you can get a brilliant assistant and a useless one (my full tour: [The Agent Harness](/blog/ai-agents-07-agent-harness)). Research now pushes this further: Google Research's [Harness²](https://github.com/google-research/harness2) lets agents propose harness edits, test them on the same task, and keep only what the evidence supports.

**Your rule.** Run evals, read traces, change **one** part of the harness, re-run, then keep or revert. One change at a time, or you won't know what helped.

## The common mistakes

- **Learning frameworks before concepts.** Frameworks change every quarter. These twenty ideas don't.
- **Jumping to multi-agent.** Start at the lowest rung and earn every step up.
- **Safety in the prompt.** Enforce it in the action guard.
- **Shipping without evals or traces.** Then every change is a guess.

## Your recap card

![Recap card: 20 agentic engineering concepts, the core, context, coordination, safety, production](/blog/agentic-engineering-20-concepts/recap.jpg)

### What you learned

- The core: a loop with a step limit, typed tool calls, validated outputs, and skills loaded on demand.
- Context is a budget: compact long runs, write memory on purpose, and grade what you retrieve.
- Coordination: start at the lowest rung, make plans data, and use multi-agent only when it pays.
- Control: rules in code, a human before the irreversible, never the full trifecta, and a sandbox for code.
- Production: evals with pass^k, traces you actually read, durable runs, and one harness change at a time.

### Exercise

Take an agent you have built or used at work. Score it from 0 to 2 on each of the 20 concepts (0 = missing, 1 = partly there, 2 = solid). Your three lowest scores are your roadmap for the next month.

## Go deeper

Each family here is a module in my course **[Agentic Design Patterns: From the Loop to Production](/courses/agentic-design-patterns)**: you build every concept on one real project, from a 12-line loop to an agent with guardrails, evals in CI, and traces in production.

If a term here was new, the [AI glossary](/glossary) has plain-language definitions, and the [learning paths](/paths) show where to start.
