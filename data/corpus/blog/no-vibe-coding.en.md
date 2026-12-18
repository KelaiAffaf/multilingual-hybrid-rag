---
title: "No Vibe Coding: Ship Real Projects With Claude Code"
summary: Vibe coding gets you a demo. This workflow gets you a project you can ship, maintain, and explain. Spec, plan, small reviewed steps, tests, then ship.
date: 2026-10-15
time: 12:00
tags: Claude Code, AI Coding, Software Engineering, Tutorial, Workflow
cover: /blog/no-vibe-coding/cover.jpg
---

## The demo worked. Then someone opened the code.

You've probably seen this story, or lived it.

A developer asks an AI agent to "build a booking app." Twenty minutes later, the app runs. The demo looks great. Everyone is impressed.

Two weeks later, a user reports a bug: two people booked the same slot. The developer opens the code to fix it, and freezes. 3,000 lines across 40 files. No tests. Three different ways of reading the database. Nobody knows which code path the booking goes through, because nobody read it when it was written.

The fix takes longer than the original build.

This has a name: **vibe coding**. You describe what you want, accept whatever the agent produces, and judge it by whether it seems to run. It's fun, and it's fine for a throwaway prototype. For anything real, it creates code nobody understands.

This article shows the other way. You still use an AI coding agent, Claude Code in this case, and you still move fast. The difference: you stay in charge of every change, and every change comes with proof that it works.

## The idea in one picture

![The shipping loop: set up once, build in small reviewed steps, ship with a fresh-eyes review, and use the escape hatches early](/blog/no-vibe-coding/no-vibe-coding-loop.svg)

Three phases:

1. **Before any code:** give the agent your rules (CLAUDE.md), write down what you're building (SPEC.md), and plan without editing anything.
2. **Build in small steps:** one step, read the diff, run the tests, fix or rewind, repeat.
3. **Ship:** commit each step, get a review from fresh eyes, deploy.

Let's walk through it on a small project: a booking API where people reserve time slots.

## What you need

- Claude Code installed. On macOS, Linux, or WSL: `curl -fsSL https://claude.ai/install.sh | bash`. On Windows, see the [official setup guide](https://code.claude.com/docs/en/overview).
- A Claude subscription or an Anthropic Console account.
- Git, and a project folder.
- Basic knowledge of one backend language. The examples use Python and FastAPI, but the workflow works for any stack.

Start Claude Code in your project folder:

```bash
mkdir booking-api && cd booking-api
git init
claude
```

## Step 1: Give the agent your rules with CLAUDE.md

Claude Code reads a file called `CLAUDE.md` at the start of every session. Think of it as the onboarding note you'd give a new teammate: how to run things, what style to follow, what never to do.

Run `/init` inside Claude Code to generate a first version from your project, then cut it down. Short beats complete. For each line, ask yourself: would the agent make a mistake without this? If not, delete it.

```markdown
# Commands
- Run tests: pytest -q
- Run the API: uvicorn app.main:app --reload

# Rules
- Python 3.12, FastAPI, SQLite through SQLAlchemy
- Every new endpoint needs a test in tests/
- Never change the database schema without a migration
- Ask before adding a new dependency
```

Commit it. Your future self, and your teammates, will thank you.

## Step 2: Write the spec before the code

This is the step vibe coding skips, and the one that saves the most time.

Ask the agent to interview you, then write the result to a file:

```text
I want to build a booking API: people reserve 30-minute slots with a coach.
Interview me about the hard parts: edge cases, data rules, what is out of scope.
Don't ask obvious questions. When we're done, write the spec to SPEC.md.
```

A good spec is short and testable. It says what's in, what's out, and how you'll know it works:

```markdown
# Booking API: spec

## In scope
- List free slots for a given day
- Book a slot (name + email)
- Cancel a booking with its ID

## Rules
- A slot can be booked once. A second booking returns 409 Conflict.
- No bookings in the past.

## Out of scope
- Payments, accounts, emails

## How we check it works
- Tests cover: free slots, booking, double booking (409), past slot (400), cancel
- `pytest -q` passes with zero failures
```

Read the double-booking rule again. That's the bug from the story, written down before a single line of code exists.

## Step 3: Plan without touching anything

Claude Code has a **plan mode**: the agent reads your files and proposes a plan, but can't edit anything. Press `Shift+Tab` until the status bar shows plan mode, then ask:

```text
Read SPEC.md and CLAUDE.md. Propose an implementation plan in small,
numbered steps. Each step must end with a test we can run. No code yet.
```

You get something like:

```text
1. Data model: Slot and Booking tables, with a unique constraint on slot_id
2. GET /slots?date= returns free slots
3. POST /bookings, with 409 on double booking and 400 for past slots
4. DELETE /bookings/{id}
```

Push back now, while changes are cheap. "Step 1 needs the unique constraint in the database, not only in Python code." "Merge steps 2 and 3? No, keep them separate." You can also press `Ctrl+G` to edit the plan yourself in your text editor.

## Step 4: Build one small step at a time

Leave plan mode (`Shift+Tab` again, or approve the plan), and ask for one step only:

```text
Do step 1 only. Write the tests first, then the code.
Run pytest and show me the output.
```

Then do the part vibe coding skips: **read the diff**. For each change, ask yourself three questions:

1. Can I explain what every changed line does?
2. Does it match the spec, and only the spec?
3. Did it touch files it had no reason to touch?

If the answer to any of them is no, say so: "Why did you change config.py? Revert that." The agent is fast. You are the one who decides.

Then the next step. Same loop: one step, read the diff, run the tests.

## Step 5: Make tests the proof, not "it looks done"

An AI agent stops when the work looks finished. Without a check it can run, "looks finished" is the only signal it has, and you end up being the test suite.

So give it a check, and ask for evidence:

```text
Run the full test suite and paste the output.
If anything fails, fix the root cause. Don't skip or weaken the test.
```

The last sentence matters. An agent under pressure to make tests pass can "fix" them by deleting the hard case. Watch for it in the diff.

Your proof for the booking API looks like this:

```text
tests/test_slots.py ....        [ 44%]
tests/test_bookings.py .....    [100%]
9 passed in 0.41s
```

Nine green tests, including the double-booking case. That's the difference between "it ran once in the demo" and "it works."

## Step 6: Ship, with a fresh pair of eyes

Commit after every step that passes, with a message that says what changed and why:

```text
Commit this step with a clear message.
```

Before you ship, get a review from someone who didn't write the code. The code's author, human or AI, is biased toward what it just wrote. Open a new session, or ask for a subagent, and give it only the diff and the spec:

```text
Use a subagent to review the full diff against SPEC.md.
Report missing requirements and untested edge cases only, not style.
```

Fix what matters, run the tests one last time, then open a pull request and deploy.

## The escape hatches

Things will go wrong. Use these early, not after the fifth failed attempt:

- **`Esc`** stops the agent mid-action. Your context stays, so you can redirect it.
- **`Esc` twice, or `/rewind`**, takes you back to an earlier checkpoint of the conversation and the code.
- **`/clear`** starts a fresh context. Use it between unrelated tasks, and after two failed corrections on the same problem: write a better prompt and start clean.
- **git** is your real safety net. Checkpoints don't track changes made by shell commands. Commit often.

## A word on security

An AI coding agent reads a lot of text you didn't write: dependencies, documentation pages, issue comments. In [my previous article](/blog/i-tricked-my-own-ai-agent), one hidden sentence took over an AI agent. Coding agents face the same risk.

Three habits keep you safe:

- Read the commands the agent wants to run, not only the code it writes.
- Keep secrets out of the repo and out of prompts. Use environment variables.
- Pre-approve the safe, routine commands (like your test command) with `/permissions`, so your attention goes to the unusual ones.

## The rules, on one card

![No vibe coding recap notes: CLAUDE.md, spec, plan mode, small steps, tests, review, and rewind](/blog/no-vibe-coding/no-vibe-coding-recap.jpg)

### What you learned

- Vibe coding gets you a demo. A workflow gets you a project you can maintain.
- Write a short CLAUDE.md and a testable SPEC.md before any code.
- Plan in plan mode, where the agent can read but not edit.
- Build one step at a time, and read every diff. If you can't explain it, don't merge it.
- Tests are the proof. Ask for evidence, and watch for weakened tests.
- A fresh session reviews better than the one that wrote the code.

### Exercise

Pick a small feature you've been putting off. Before opening Claude Code, write a five-line SPEC.md with one "out of scope" line and one "how we check it works" line. Then run the loop: plan, one step, diff, tests, commit. Time yourself, and compare it with your usual approach. Reply to the newsletter and tell me how it went.

## Want to go further?

This workflow is the core of my course **[Claude Code: Design, Build, and Ship Real Projects](/courses/claude-code-ship-real-projects)**. You take one project from idea to production, with specs, tests, reviews, and deployment, in English, French, or Arabic.

[Subscribe to the newsletter](/#newsletter) to get the next tutorial.

*codewithAfaf is independent and not affiliated with Anthropic. Commands and shortcuts are from the official Claude Code documentation as of October 2026; check the [Claude Code docs](https://code.claude.com/docs/en/best-practices) for the latest.*
