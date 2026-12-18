---
title: "AI Agents 07: The Agent Harness: Everything Around the Model That Makes It Work"
summary: The model is the engine. The harness is the rest of the car. A tour of every part, from the loop and tools to RAG, memory, guardrails, observability, and skills, plus how to choose a framework.
date: 2026-10-15
time: 17:00
series: AI Agents, Explained Over Coffee
part: 7
tags: AI Agents, Frameworks, Architecture, RAG, Orchestration
cover: /blog/ai-agents-07-agent-harness/cover.jpg
---

## The engine is not the car

Here we are, the last part of the series. Grab your biggest mug, this one ties everything together.

When people compare agents, they often compare models: this one is smarter, that one is faster. But put the same model in two different products, and you can get a brilliant assistant and a useless one.

The difference is the **harness**: everything around the model that turns raw intelligence into reliable work. If the model is the engine, the harness is the rest of the car: steering, brakes, dashboard, seat belts, and a map.

## The parts of a harness

![An agent harness surrounds the model with the loop, context management, tools, knowledge and memory, orchestration, guardrails, observability, and skills](/blog/ai-agents-07-agent-harness/diagram.svg)

Let's walk around the car. You'll recognize every part from earlier in the series.

**1. The loop** ([Part 1](/blog/ai-agents-01-what-is-an-ai-agent)). Think, act, observe, with a step limit and a clear way to stop. The heartbeat of every agent.

**2. Context management** ([Part 4](/blog/ai-agents-04-scaling-ai-agents)). Decides what goes on the model's desk at each step: the system prompt, the relevant history, summaries of old steps, the right documents. Most agent quality problems are context problems in disguise.

**3. Tools and protocols** ([Part 2](/blog/ai-agents-02-mcp-a2a-acp-apis)). The hands: function calls, MCP servers, A2A connections to other agents. The harness runs the tools, handles their errors, and feeds results back.

**4. Knowledge and memory.** RAG to look up documents, plus memory that survives between sessions. The library card from Part 1.

**5. Orchestration** ([Part 3](/blog/ai-agents-03-aot-vs-jit-workflows)). Fixed workflows, dynamic agents, or a hybrid. Also: subagents, handoffs between agents, and when to ask a human.

**6. Guardrails and permissions.** What the agent may do without asking, what needs confirmation, and what is never allowed. Input checks (like spotting prompt injection) and output checks (like validating JSON before saving it).

**7. Observability** ([Part 5](/blog/ai-agents-05-monitoring-ai-agents)). Traces, costs, behavior signals, and evals. Your dashboard.

**8. Skills** ([Part 6](/blog/ai-agents-06-agent-skills)). Packaged expertise, loaded only when needed.

## A harness in 40 lines

To see how the parts fit, here's a tiny harness. Each comment names the part it implements:

```python
def run(goal: str, user, max_steps: int = 10) -> str:
    trace = start_trace(goal, user)                                 # 7. observability
    if looks_like_injection(goal):                                  # 6. guardrails (input)
        return "I can't help with that request."

    skills = match_skills(goal)                                     # 8. skills (descriptions only)
    docs = retrieve(goal, top_k=3)                                  # 4. knowledge (RAG)
    memory = load_memory(user)                                      # 4. memory
    context = build_context(goal, docs, memory, skills)             # 2. context management

    for step in range(max_steps):                                   # 1. the loop
        decision = llm(context, tools=TOOLS)
        log_step(trace, decision)

        if decision.type == "final_answer":
            answer = decision.text
            if not passes_output_checks(answer):                    # 6. guardrails (output)
                return hand_to_human(goal, trace)                   # 5. orchestration
            save_memory(user, goal, answer)
            return answer

        if TOOLS[decision.tool_name].writes and not user.confirms(decision):
            context = add(context, "User declined this action.")    # 6. permissions
            continue

        result = safe_call(TOOLS[decision.tool_name], decision.arguments)  # 3. tools
        context = compact(add(context, result))                     # 2. keep the desk tidy

    return hand_to_human(goal, trace)                               # 5. a clean exit
```

Every helper in there (`build_context`, `safe_call`, `compact`) hides real engineering. That engineering is what frameworks sell you.

## Frameworks: buying a harness instead of building one

An agent framework gives you ready-made harness parts. A few popular ones as I write this:

- **LangGraph:** agents and workflows as graphs, strong for hybrid AOT and JIT designs.
- **OpenAI Agents SDK:** lightweight agents with tools, handoffs, and guardrails.
- **Google ADK (Agent Development Kit):** multi-agent apps, close to Google Cloud and A2A.
- **Claude Agent SDK:** the harness behind Claude Code, for agents that work with files, commands, and skills.
- **CrewAI:** teams of role-based agents working together.
- **LlamaIndex:** strong on RAG and document-heavy agents.

The landscape changes fast, so check each project's current docs before committing.

## How to choose

Ask these questions, in this order:

1. **What's your hardest part?** Documents and retrieval, multi-step workflows, multi-agent collaboration, or coding and file work? Pick the framework that's strongest there.
2. **How much control do you need?** Graph-based frameworks give you precise control over steps. Lighter SDKs get you started faster.
3. **Where does it run?** Your cloud, your language, your existing stack.
4. **Can you see inside it?** Good tracing support is not optional (remember Part 5).
5. **Can you leave?** Prefer open standards (MCP, A2A, skills) so your tools and skills survive a framework change.

And a confession from someone who builds these systems for a living: **for your first agent, write the loop yourself**, like the 20 lines in Part 1. You'll understand every framework much faster once you've felt the problems they solve.

## Common mistakes

- **Blaming the model for a harness problem.** Bad context, vague tools, or no guardrails make any model look bad.
- **Picking a framework before knowing your hardest problem.**
- **Building every part from scratch in production.** Learn by building; ship with proven parts.
- **No observability until something breaks.**
- **Locking your tools into one framework.** Wrap them as MCP servers or plain functions you can move.

## Your recap card

<figure class="video"><video src="/blog/ai-agents-07-agent-harness/recap.mp4" poster="/blog/ai-agents-07-agent-harness/recap.jpg" controls muted playsinline preload="none" aria-label="Agent harness recap notes: loop, context, tools, knowledge, orchestration, guardrails, observability, and skills around the model"></video><figcaption>Watch the recap card being drawn, or <a href="/blog/ai-agents-07-agent-harness/recap.jpg" target="_blank" rel="noopener">open the full card</a> to save it.</figcaption></figure>

### What you learned

- The model is the engine; the harness is the car around it.
- A harness has eight parts: loop, context, tools, knowledge and memory, orchestration, guardrails, observability, and skills.
- Frameworks sell ready-made harness parts. Choose based on your hardest problem, your need for control, and observability.
- Build one small harness yourself to learn, then use proven parts to ship.

### Exercise, the series finale

Take the tiny agent you designed in Part 1. For each of the eight harness parts, write one sentence: how will your agent handle it? Any part you leave blank is where your agent will fail first.

## Thank you for reading the series

Seven parts, seven recap cards, and a lot of coffee. If this series helped you, the best thank-you is to share it with one developer who's starting with agents.

I go deeper, with hands-on projects, in my course **[AI Agents: Build and Evaluate](/courses/ai-agents-build-and-evaluate)**. And [subscribe to the newsletter](/#newsletter) for the next series. I have a few ideas brewing (pun fully intended).
