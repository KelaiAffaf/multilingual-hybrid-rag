---
title: "AI Agents 01: What Is an AI Agent, Really? A Brain, a Library Card, and a Pair of Hands"
summary: The friendliest introduction to AI agents you'll read this week. What makes an agent more than a chatbot, where its knowledge comes from, and how it takes action.
date: 2026-10-15
time: 18:00
series: AI Agents, Explained Over Coffee
part: 1
tags: AI Agents, LLM, Tools, RAG, Beginner
cover: /blog/ai-agents-01-what-is-an-ai-agent/cover.jpg
---

## Grab a coffee, we're meeting agents today

Welcome to a new series! Over seven articles, we're going to take AI agents apart, piece by piece, the way I take apart a good novel: characters first, then the plot, then the twists nobody saw coming.

My rule for this series: every concept gets a picture, a bit of code, and a recap card you can save. Grab a coffee (and a square of chocolate, I won't judge). Let's start with the big question.

## Chatbot vs agent: what's the difference?

A chatbot **talks**. You ask, it answers, the end.

An agent **works**. You give it a goal, and it figures out the steps, uses tools, checks the results, and keeps going until the job is done, or until it decides it needs your help.

Here's my favorite way to picture it. An AI agent has three parts:

1. **A brain:** the language model. It reads, reasons, and decides what to do next.
2. **A library card:** its knowledge sources. Everything it can look up beyond what it memorized during training.
3. **A pair of hands:** its tools. The actions it can take in the world: search, write a file, send an email, call an API.

And around those three parts, there's a loop that keeps it going. That loop is the real secret.

![An AI agent in one picture: a goal goes in, the loop of think, act, observe runs until the goal is met, using knowledge sources and tools](/blog/ai-agents-01-what-is-an-ai-agent/diagram.svg)

## Part 1: The brain (the model)

The language model is the reasoning engine. On its own, it's like a brilliant friend who read the whole library ten years ago, but has been locked in a room since. It knows a lot, it reasons well, and it has no idea what happened this morning.

Two things limit the brain:

- **A knowledge cutoff.** It only knows what was in its training data.
- **A context window.** It can only "see" a limited amount of text at once. Think of it as the desk space where it spreads out its notes.

Everything else in an agent exists to work around these two limits.

## Part 2: The library card (knowledge sources)

An agent gets knowledge from four places. I like to sort them like shelves in a library:

| Shelf | What it is | Example |
| --- | --- | --- |
| **Memorized** | What the model learned in training | "What is photosynthesis?" |
| **On the desk** | What you put in the prompt | The document you ask it to summarize |
| **Looked up** | Retrieved on demand (RAG, search) | Your company's policy PDF, found by search |
| **Remembered** | Saved from past sessions (memory) | "This user prefers answers in French" |

The most important shelf in real apps is **looked up**. This is RAG (Retrieval-Augmented Generation): before answering, the agent searches your documents, picks the relevant passages, and puts them on its desk. Same brain, much better answers, and it can cite its sources.

Remember: the desk is small. Good agents don't dump the whole library onto it. They fetch the right three pages.

## Part 3: The hands (tools and actions)

Tools turn an agent from a talker into a doer. A tool is a function the model can ask to call, described in plain language:

```python
tools = [
    {
        "name": "search_books",
        "description": "Search the library catalog by title, author, or topic.",
        "parameters": {"query": "string"},
    },
    {
        "name": "reserve_book",
        "description": "Reserve a book for the user. Ask for confirmation first.",
        "parameters": {"book_id": "string"},
    },
]
```

Here's the part that surprises people: **the model never runs the tool itself**. It writes a request like "call `search_books` with `query='Arabic poetry'`", and your code runs the function and sends the result back. You stay in control of what actually happens.

Tools come in two flavors, and the difference matters a lot:

- **Read tools** look things up: search, read a file, check the weather. Low risk.
- **Write tools** change the world: send an email, pay, delete. These need guardrails, like asking the user for confirmation.

## The loop: where the magic happens

Now let's connect everything. An agent runs a loop, often called **think, act, observe**:

1. **Think:** read the goal and everything so far. Decide the next step.
2. **Act:** call a tool (or answer, if done).
3. **Observe:** read the tool's result, add it to the desk.
4. Repeat until the goal is met.

Here is the whole idea in about 20 lines of Python. `llm()` stands for any model call:

```python
def run_agent(goal: str, tools: dict, max_steps: int = 8) -> str:
    history = [f"Goal: {goal}"]

    for step in range(max_steps):
        decision = llm(history, tools=list(tools))   # Think

        if decision.type == "final_answer":
            return decision.text                      # Done

        tool = tools[decision.tool_name]              # Act
        result = tool(**decision.arguments)

        history.append(f"Called {decision.tool_name}: {result}")  # Observe

    return "I couldn't finish in time. Here's what I found so far: ..."
```

Look at `max_steps`. That one line is a safety rail. Without it, a confused agent can loop forever and burn your budget. Every real agent has a limit like this.

## A tiny story to make it stick

You tell a library agent: *"Find me a short novel by an Algerian author and reserve it."*

- **Think:** I need to search the catalog.
- **Act:** `search_books("Algerian author novel")`
- **Observe:** 12 results.
- **Think:** the user wants *short*. Let me check page counts.
- **Act:** `get_details(...)` for the top results.
- **Observe:** one is under 200 pages.
- **Think:** reserving changes something, so I should confirm first.
- **Answer:** "I found one under 200 pages. Want me to reserve it?"

That last step is my favorite. A good agent knows when to stop and ask.

## Common mistakes when starting with agents

- **Giving it every tool.** More tools mean more confusion. Start with three.
- **Vague tool descriptions.** The model picks tools by reading their descriptions. Write them like instructions for a new teammate.
- **No step limit.** Always cap the loop.
- **No confirmation on write tools.** Anything that sends, pays, or deletes should ask first.
- **Forgetting that tool results are untrusted.** A web page can contain instructions aimed at your agent. That's [prompt injection](/blog/i-tricked-my-own-ai-agent), and it's real.

## Your recap card

<figure class="video"><video src="/blog/ai-agents-01-what-is-an-ai-agent/recap.mp4" poster="/blog/ai-agents-01-what-is-an-ai-agent/recap.jpg" controls muted playsinline preload="none" aria-label="AI agent recap notes: brain, knowledge, tools, and the think-act-observe loop"></video><figcaption>Watch the recap card being drawn, or <a href="/blog/ai-agents-01-what-is-an-ai-agent/recap.jpg" target="_blank" rel="noopener">open the full card</a> to save it.</figcaption></figure>

### What you learned

- A chatbot talks. An agent works toward a goal.
- An agent = a brain (model) + a library card (knowledge) + hands (tools), held together by a loop.
- Knowledge comes from four shelves: memorized, on the desk, looked up (RAG), and remembered.
- The model asks for tools. Your code runs them, so you stay in control.
- Think, act, observe, repeat, with a step limit and confirmation before risky actions.

### Exercise

Pick a task you do every week (planning meals, sorting emails, finding a book). Write down: the goal, three tools the agent would need, and which of them should ask before acting. That's your first agent design, no code required.

**Next in the series:** agents need to talk to tools, to data, and to other agents. MCP, A2A, ACP, plain APIs: which is which? See you in Part 2, bring your coffee.
