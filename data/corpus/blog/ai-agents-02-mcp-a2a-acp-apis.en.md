---
title: "AI Agents 02: MCP, A2A, ACP, or Plain APIs? How AI Agents Talk to the World"
summary: Four acronyms, one simple map. When an agent talks to tools, use MCP. When it talks to other agents, use A2A. And sometimes, a plain API is all you need.
date: 2026-10-15
time: 17:50
series: AI Agents, Explained Over Coffee
part: 2
tags: AI Agents, MCP, A2A, Protocols, APIs
cover: /blog/ai-agents-02-mcp-a2a-acp-apis/cover.jpg
---

## The alphabet soup problem

If you follow AI news, you've seen these letters everywhere: MCP, A2A, ACP. Every week someone says one of them "changes everything."

Let's calm down, pour a coffee, and draw a simple map. By the end of this article, you'll know which one to use, and when a plain old API is still the best choice.

In [Part 1](/blog/ai-agents-01-what-is-an-ai-agent), we saw that an agent has a brain, a library card, and a pair of hands. Today's question: **how do those hands plug into the world?**

## The one-sentence version

- **API:** how any program talks to any service. Agents included.
- **MCP (Model Context Protocol):** how an agent plugs into **tools and data**. Think of it as a universal adapter.
- **A2A (Agent2Agent):** how an agent talks to **another agent**, as a colleague.
- **ACP (Agent Communication Protocol):** IBM's agent-to-agent protocol, which has since merged into A2A.

Here's the picture I keep in my head: MCP connects an agent **down** to its tools. A2A connects agents **sideways** to each other.

![MCP connects an agent down to tools and data; A2A connects agents sideways to each other; plain APIs sit underneath everything](/blog/ai-agents-02-mcp-a2a-acp-apis/diagram.svg)

## APIs: the foundation (and still great)

An API is a contract: send this request, get that response. Your weather app uses one. Your bank uses hundreds.

An agent can call APIs directly. You write a tool function, the function calls the API, done:

```python
import requests

def get_weather(city: str) -> str:
    """Return today's weather for a city."""
    r = requests.get("https://api.example.com/weather", params={"city": city}, timeout=10)
    return r.json()["summary"]
```

**When a plain API is enough:** one agent, a few tools, all in your own code. Don't add a protocol just because it's trendy. Simple beats clever.

The problem appears when you have **many agents and many tools**. Every agent needs its own glue code for every service. Ten agents times twenty tools is two hundred little adapters to maintain. That's where protocols come in.

## MCP: the universal adapter for tools and data

MCP was introduced by Anthropic in late 2024 and is now an open standard hosted by the Linux Foundation's Agentic AI Foundation.

The idea: wrap a tool or data source once as an **MCP server**, and any MCP-compatible agent (the **client**) can use it. Like a USB-C port for AI: one plug shape, many devices.

An MCP server can offer three kinds of things:

- **Tools:** actions the agent can call (search, create a ticket).
- **Resources:** data the agent can read (files, database rows).
- **Prompts:** reusable prompt templates.

Here's a tiny MCP server with the official Python SDK. It gives any agent access to a book catalog:

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("library")

@mcp.tool()
def search_books(query: str) -> list[str]:
    """Search the library catalog by title, author, or topic."""
    return catalog.search(query)  # your own search code

if __name__ == "__main__":
    mcp.run()
```

That's it. Write it once, and every MCP client (coding agents, desktop assistants, your own agents) can use your catalog.

**Use MCP when:** you want the same tools available to several agents or apps, or you want to use the many MCP servers others have already built.

**Watch out for:** an MCP server can give an agent real power over your systems. Install only servers you trust, and give each one the smallest access it needs.

## A2A: when agents work as a team

MCP treats the thing on the other side as a **tool**: predictable, obedient, no opinions.

But sometimes the thing on the other side is **another agent**, with its own goals, its own tools, and its own way of working. You don't call it like a function. You delegate to it, like asking a colleague: "Can you handle the travel booking? Tell me when it's done."

That's A2A (Agent2Agent). Google started it, and it's now hosted by the Linux Foundation too. Its main ideas:

- **Agent Cards:** each agent publishes a small JSON file describing who it is and what it can do, so other agents can discover it.
- **Tasks:** work is delegated as a task with a lifecycle (submitted, working, completed, failed), which suits jobs that take minutes or hours.
- **Opaque agents:** agents collaborate without exposing their internal prompts, memory, or tools. Like two companies working together without sharing their secret recipes.

A simplified Agent Card looks like this:

```json
{
  "name": "Book Club Planner",
  "description": "Plans book club meetings: picks a date, a café, and a reading list.",
  "url": "https://agents.example.com/book-club",
  "version": "1.0.0",
  "capabilities": { "streaming": true },
  "skills": [
    { "id": "plan-meeting", "name": "Plan a meeting", "description": "Find a date and a café for the group." }
  ]
}
```

**Use A2A when:** different agents, possibly built by different teams or companies, need to delegate work to each other.

## ACP: a short story with a happy ending

ACP (Agent Communication Protocol) was IBM's take on agent-to-agent communication, built around simple REST-style messages. Instead of competing forever, it joined forces with A2A under the Linux Foundation, and IBM now points ACP users to a migration guide toward A2A.

The lesson I love here: the ecosystem is consolidating. You don't need to learn ten protocols. For new projects, think **MCP for tools, A2A for agents**.

## So, which one do I pick?

| Your situation | Pick |
| --- | --- |
| One agent, a few services, all your code | Plain API calls as tools |
| The same tools shared across agents or apps | MCP |
| Using existing integrations (GitHub, Drive, databases) | MCP servers |
| Agents from different teams delegating work | A2A |
| An old ACP project | Plan the move to A2A |

And they combine nicely. A realistic setup: a "trip planner" agent uses **MCP** to reach a flights database, delegates hotel booking to a partner's agent through **A2A**, and both of them call **APIs** under the hood.

## Common mistakes

- **Using a protocol for one tool in one app.** A function call is fine. Add MCP when sharing starts to hurt.
- **Treating another agent like a tool.** Agents are slower and less predictable. Design for tasks that take time and can fail.
- **Trusting every server you find.** An MCP server or remote agent is code you let near your data. Review it like a dependency.
- **Forgetting auth.** Both MCP and A2A support authentication. Use it, especially for anything that writes.

## Your recap card

<figure class="video"><video src="/blog/ai-agents-02-mcp-a2a-acp-apis/recap.mp4" poster="/blog/ai-agents-02-mcp-a2a-acp-apis/recap.jpg" controls muted playsinline preload="none" aria-label="Agent protocols recap notes: API, MCP, A2A, ACP, and when to use each"></video><figcaption>Watch the recap card being drawn, or <a href="/blog/ai-agents-02-mcp-a2a-acp-apis/recap.jpg" target="_blank" rel="noopener">open the full card</a> to save it.</figcaption></figure>

### What you learned

- APIs are the foundation. For small setups, they're all you need.
- MCP plugs an agent into tools, data, and prompts. Write a server once, use it everywhere.
- A2A lets agents delegate tasks to other agents, discovered through Agent Cards.
- ACP merged into A2A. For new projects: MCP for tools, A2A for agents.

### Exercise

Draw your dream setup on paper: one main agent, two tools, one partner agent. Label each arrow API, MCP, or A2A. If every arrow says MCP, ask yourself again which of those "tools" are really agents.

**Next in the series:** should your agent follow a recipe, or improvise like a jazz musician? Pre-planned vs dynamic workflows, in Part 3.
