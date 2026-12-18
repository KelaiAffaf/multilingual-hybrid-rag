---
title: "Agentic Patterns 04: Keep the Loop Inside the Lines: Guardrails, Humans, and Budgets"
summary: An agent with tools can do real damage. Guardrails at three points, a human at the irreversible moments, budgets in code, and the security model every agent builder should know.
date: 2026-10-16
time: 11:30
series: Agentic Design Patterns
part: 4
tags: AI Agents, Design Patterns, Security, Guardrails, Human-in-the-Loop
cover: /blog/agentic-patterns-04-control-the-loop/cover.jpg
---

> This series is a free taste of my course **[Agentic Design Patterns: From the Loop to Production](/courses/agentic-design-patterns)**. This post covers module 4, where in the course you add the full control layer to your agent and run a security review on it.

## A prompt is a wish

Writing "never delete customer data" in a system prompt feels safe. It isn't. The model follows instructions most of the time, which is a lovely property for a writing assistant and a terrible one for a permission system.

So here's the rule for this whole post: **rules live in code, not in the prompt.** The prompt explains. The code enforces.

![Guardrails on input, actions, and output, a human approval step, and budgets](/blog/agentic-patterns-04-control-the-loop/diagram.svg)

## Guardrails at three points

Think of three checkpoints around the loop:

| Checkpoint | What it checks | Typical tools |
| --- | --- | --- |
| **Input guard** | Before the agent sees the request: injection attempts, personal data, off-topic requests | Rules, small classifiers |
| **Action guard** | Before every tool call runs: permissions, allow lists, budgets, rate limits | Plain code, policy tables |
| **Output guard** | Before the user sees the answer: policy, format, grounding in sources | Schema validation, checks, a small judge |

Guardrails should be **cheap and fast**. Where you can, run them in parallel with the agent so they add no waiting time.

The action guard is the one people forget, and the one that matters most:

```python
POLICY = {
    "search_orders": {"mode": "read"},
    "issue_refund":  {"mode": "write", "needs_approval": True, "max_amount": 200},
    "delete_account": {"mode": "forbidden"},
}

def guard(call, user):
    rule = POLICY.get(call.name)
    if rule is None or rule["mode"] == "forbidden":
        return Block(f"{call.name} is not allowed for this agent.")
    if not user.can(call.name):
        return Block("This user can't do that.")
    if call.name == "issue_refund" and call.arguments["amount"] > rule["max_amount"]:
        return NeedsHuman("Refund above the automatic limit.")
    if rule.get("needs_approval"):
        return NeedsHuman("Write action: ask first.")
    return Allow()
```

## A human at the irreversible moments

Payments, deletions, emails to customers: anything you can't undo gets a human gate, at least until you have production evidence that the agent gets it right.

The trick is to build the pause as an **interrupt, not a wait**:

1. The agent proposes the action.
2. Your code **saves a checkpoint** of the full state, with a run ID.
3. A person gets a notification: approve, edit, or reject.
4. Hours or days later, the run **resumes from the checkpoint** by its ID.

Nothing sits in memory waiting. If a server restarts in the meantime, nothing is lost. Then, as your traces show the agent is reliable, you relax the gates one action type at a time.

## Budgets: more than one way to stop

Every loop needs several exits, enforced in code:

- **Max steps**, for example 8 or 15 depending on the task
- **A token budget** per run
- **A timeout** on the whole run, and on each tool call
- **A cost ceiling** per run, in real money
- **Loop detection:** the same tool with the same arguments twice in a row is a red flag

And decide what happens when a limit is hit: return a partial result with a clear flag, never a crash and never silence.

## The lethal trifecta

Security researcher Simon Willison named the combination that turns an agent into a data leak. The **lethal trifecta** is an agent that has all three of:

1. **Access to private data** (your emails, your database, your files)
2. **Exposure to untrusted content** (web pages, uploaded documents, incoming emails)
3. **A way to communicate externally** (sending emails, calling URLs, even rendering an image link)

With all three, a hidden instruction in a document can make the agent read something private and send it out. I showed how easily a hidden sentence takes control in [I Tricked My Own AI Agent](/blog/i-tricked-my-own-ai-agent).

The most reliable fix is architectural: **remove one leg.** An agent that reads untrusted web pages shouldn't also hold access to customer records and an email tool. Split it into two agents with different permissions, or put a human gate on the outbound leg.

## Common mistakes

- **Safety rules only in the prompt.** Enforce them in the action guard.
- **A blocking wait for approval.** Use checkpoints and resume by run ID.
- **One budget.** Steps, tokens, time, and money each catch different failures.
- **All three legs of the trifecta in one agent.** Remove one.

## Your recap card

![Recap card: control the loop, guardrails, human gates, budgets, lethal trifecta](/blog/agentic-patterns-04-control-the-loop/recap.jpg)

### What you learned

- Rules live in code. The prompt explains, the code enforces.
- Guard the input, every action, and the output.
- Irreversible actions get a human gate built as an interrupt with checkpoints.
- Budgets need several exits: steps, tokens, time, cost, and loop detection.
- Private data + untrusted content + external communication is the lethal trifecta. Remove one leg.

### Exercise

List every tool your agent can call. Mark each one read, write, or forbidden, and write the policy table in code. Then check your agent for the three legs of the trifecta. If all three are there, decide which one you'll remove.

## Go deeper in the full course

In **module 4** of [Agentic Design Patterns](/courses/agentic-design-patterns), you add input, action, and output guardrails, a human approval step with checkpoints, and budgets to your agent, then run a full security review using the trifecta.

**Next in the series:** memory and agentic RAG, or how your agent stays useful from one conversation to the next. See you in Part 5.
