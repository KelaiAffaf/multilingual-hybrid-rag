---
title: "Logs Talk. Learn to Read Them."
summary: The answer is often already in your logs. Here is how to find it.
date: 2026-10-29
time: 17:00
tags: Debugging, Logs, VS Code, Observability, AI Agents, Python
cover: /blog/learn-to-read-logs/cover.jpg
---

## The red screen

You know the scene. The coffee is getting cold, the terminal scrolls, hundreds of red lines. The reflex: scroll to the bottom, copy the last error, paste it into a chatbot, and hope.

Sometimes it works. Often it doesn't, because **the last line is rarely the cause**. It's the end of the story, not the beginning.

Logs tell a story, in order, with the time, the place, and the characters. Like a good detective novel, the clue has been there since page 3. You just need to learn to read.

## Anatomy of a log line

Here is a real line, seen while building this site:

```text
2026-10-26T10:22:42Z ERROR [TypeOrmModule] req=7f3a Unable to connect to the database port=5433
```

![Anatomy of a log line in six parts, and the five levels from DEBUG to FATAL](/blog/learn-to-read-logs/anatomy.svg)

Six parts, six questions:

1. **Timestamp**: *when?* Always in UTC, or you'll compare times from different time zones.
2. **Level**: *how serious?*
3. **Source**: *which component?* Here, the module that talks to the database.
4. **Request ID**: *which request?* The thread that ties together every line of one action.
5. **Message**: *what happened?*
6. **Context**: *with which values?* Here, port 5433.

A line without a timestamp, an ID or context is a witness who says "something happened." Not much use in court.

## Levels: who shouts, who whispers

| Level | Meaning | What to do |
|---|---|---|
| DEBUG | Details for developers | Turn on only to investigate |
| INFO | Normal events | Read to follow what happened |
| WARN | Odd, but still working | Watch it, often an early sign |
| ERROR | An operation failed | Investigate |
| FATAL | The app stops | Investigate now |

**WARN** lines deserve more attention than they get. A "retrying" or "slow query" repeated for an hour before an outage is often page 3 of the novel.

## The 6-step method

![A six-step method for reading logs, and a real cascade of errors from one cause](/blog/learn-to-read-logs/method.svg)

**1. The symptom.** Write one sentence: what is wrong, since when, for whom. "The site returns 502 since 10:22 for everyone." That sentence guides the search.

**2. Narrow down.** One service, one time window. Not a week of logs.

```bash
grep -n "2026-10-26T10:2" app.log | less
```

**3. Find the first error, not the last.** This step changes everything. One cause often produces a cascade. In our real story:

```text
10:22:30 ERROR [TypeOrmModule] connect ECONNREFUSED 127.0.0.1:5433
10:22:33 ERROR [TypeOrmModule] Unable to connect to the database. Retrying (1)...
...
10:22:54 ERROR [TypeOrmModule] Unable to connect to the database. Retrying (9)...
10:22:54 ERROR [ExceptionHandler] connect ECONNREFUSED 127.0.0.1:5433
```

The last line says "the app gave up." The first line says why: **nothing is listening on port 5433**. The database was stopped. To find it fast:

```bash
grep -n -m 1 "ERROR" app.log      # the first error and its line number
grep -n -B 5 -A 5 "ECONNREFUSED" app.log   # with 5 lines before and after
```

**4. Follow the ID.** A request often crosses several services: front end, API, database, an LLM. With a request ID, one search shows its whole path.

```bash
grep "req=7f3a" api.log worker.log
```

**5. Read the stack trace.** See below.

**6. Prove it.** State a hypothesis ("the database is stopped"), test it (`pg_isready`), fix it, then check that the error does not come back. A fix without proof is a guess.

## Reading a stack trace without panic

A stack trace is the pile of function calls at the moment of the error. Example from a small RAG app in Python:

```text
Traceback (most recent call last):
  File "/app/main.py", line 42, in answer
    context = build_context(docs)
  File "/app/rag.py", line 18, in build_context
    return "\n".join(d["text"] for d in docs)
KeyError: 'text'
```

Three rules:

- **In Python, read the last line first.** It's the error type and value: the key `'text'` does not exist.
- **Then go up to your own code.** The first file that belongs to you, starting from the bottom: `rag.py`, line 18.
- **Skip library frames**, unless your code appears nowhere.

Here, the documents returned by the vector database had a `content` key, not `text`. Two minutes, not two hours.

In JavaScript and Java, it's the other way round: the error is **at the top**, followed by calls from most recent to oldest.

```text
TypeError: Cannot read properties of undefined (reading 'map')
    at renderList (/app/src/list.js:12:23)
    at handler (/app/src/routes.js:40:10)
    at Layer.handle (/app/node_modules/express/lib/router/layer.js:95:5)
```

Read the first line, then the first file outside `node_modules`: `list.js`, line 12. Something that should be a list is `undefined`.

## When logs aren't enough: VS Code's debug mode

Logs tell you what happened. The **debugger** lets you pause the program right before the crash and look inside. Let's take the JavaScript error again, in a small `report.js` script that prints orders from an `orders.json` file.

### 1. Read the crash in the terminal

![VS Code terminal: the script crashes with a TypeError, and the stack trace points to report.js line 9](/blog/learn-to-read-logs/vscode-1-crash.jpg)

1. **The message**: we call `.map` on something that is `undefined`.
2. **The first frame in our code**: `report.js`, line 9, column 21. The lines below belong to Node.js, so we skip them.

We know *where*. Now we need *why*.

### 2. Set a breakpoint and start the debugger

![VS Code: a red breakpoint on line 9 and the Start Debugging button in the Run and Debug view](/blog/learn-to-read-logs/vscode-2-breakpoint.jpg)

1. **Breakpoint**: click left of line number 9 (or put the cursor on the line and press `F9`). A red dot appears.
2. **Start**: open the *Run and Debug* view (`Ctrl+Shift+D`, `Cmd+Shift+D` on Mac), pick the configuration, then click ▷ or press `F5`.

The configuration lives in `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "type": "node",
      "request": "launch",
      "name": "Debug report.js",
      "program": "${workspaceFolder}/report.js",
      "cwd": "${workspaceFolder}"
    }
  ]
}
```

### 3. The program is paused: look inside

![VS Code paused on line 9: debug toolbar, highlighted line, the data variable in the Variables panel, and the call stack](/blog/learn-to-read-logs/vscode-3-paused.jpg)

1. **The debug toolbar**: continue (`F5`), step over (`F10`), step into (`F11`), step out (`Shift+F11`), restart, stop.
2. **The highlighted line**: the next line to run. The crash hasn't happened yet.
3. **Variables**: `data` holds `page` and `results`. There is **no `items` key**. That's the cause.
4. **Call stack**: who called `renderList`, and from which line. It's the stack trace, but live.

### 4. Test a hypothesis in the debug console

![Debug console: Object.keys(data) returns page and results, and data.items is undefined](/blog/learn-to-read-logs/vscode-4-console.jpg)

In the *Debug Console* tab, type JavaScript expressions while the program is paused:

1. `Object.keys(data)` returns `['page', 'results']`.
2. `data.items` is `undefined`.

Hypothesis proven: the API returns `results`, the code reads `items`. The fix: `data.results.map(...)`. Step 6 of the method, done.

### Three settings that save time

- **Uncaught Exceptions**: tick this box in the *Breakpoints* panel. The debugger stops exactly where the error is thrown, with no guessing where to put a breakpoint.
- **Conditional breakpoint**: right-click the margin, *Add Conditional Breakpoint*, then for example `o.total > 5000`. It only pauses in the case you care about.
- **Logpoint**: right-click the margin, *Add Logpoint*. It prints a message to the console without changing the code. A `console.log` that will never end up in a commit.

### What about Python?

Same idea, same panels. Install Microsoft's **Python** and **Python Debugger** extensions, then use this configuration:

```json
{
  "name": "Python: current file",
  "type": "debugpy",
  "request": "launch",
  "program": "${file}",
  "console": "integratedTerminal"
}
```

On the `KeyError: 'text'` example, a breakpoint on `rag.py` line 18 shows in *Variables* that each document has a `content` key, not `text`.

## Signatures to recognize at a glance

Some messages come up so often that they are a clue on their own.

| Message | Likely cause | First move |
|---|---|---|
| `ECONNREFUSED` | The target service is not running, or wrong port | Check it is started and the port |
| `ETIMEDOUT`, `timeout` | Slow service, network, firewall | Measure latency, check the network |
| `429 Too Many Requests` | Rate limit hit (an LLM API, for example) | Slow down, retry with growing delays |
| `401` / `403` | Missing, expired or under-privileged key | Check the key's environment variable |
| `OOMKilled`, exit code `137` | Out of memory | Smaller batches, more memory |
| `KeyError`, `NoneType has no attribute` | Missing data or unexpected shape | Print the data just before the failing line |
| `context_length_exceeded` | Prompt too long for the model | [Count the tokens](/tools/token-counter), summarize or split |
| CORS error in the browser | The server does not allow the origin | Check the API's CORS settings |

## Logs a machine can read

Free-text logs read well by eye, badly at scale. **Structured logs** (one JSON line per event) can be filtered in one command. In Python, with no extra library:

```python
import json, logging, sys, time, uuid

class JsonFormatter(logging.Formatter):
    converter = time.gmtime  # timestamps in UTC

    def format(self, record):
        entry = {
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%SZ"),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        entry.update(getattr(record, "ctx", {}))
        return json.dumps(entry, ensure_ascii=False)

handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
log = logging.getLogger("rag")
log.addHandler(handler)
log.setLevel(logging.INFO)

req = uuid.uuid4().hex[:8]
log.info("search done", extra={"ctx": {"req": req, "docs": 5, "ms": 132}})
log.error("llm call failed", extra={"ctx": {"req": req, "status": 429}})
```

Output:

```json
{"ts": "2026-10-29T16:00:49Z", "level": "ERROR", "logger": "rag", "msg": "llm call failed", "req": "a6a1284e", "status": 429}
```

And to filter with `jq`:

```bash
jq -c 'select(.level == "ERROR")' app.log        # every error
jq -c 'select(.req == "a6a1284e")' app.log       # one request, end to end
jq -c 'select(.ms > 100) | {msg, ms}' app.log    # slow events, chosen fields
```

In the terminal, on the logs the script produced:

![Terminal: grep finds the first error with its line number, then jq filters errors and slow operations](/blog/learn-to-read-logs/terminal-grep-jq.jpg)

1. `grep -n -m 1 ERROR`: the first error, on line 2.
2. `jq`: errors only, with all their fields.
3. `jq`: only what takes over 100 ms, with just the message and duration.

## Reading an AI agent's trace

An AI agent is a series of steps: LLM calls, tool calls, results. Each step is a log, and together they form a **[trace](/glossary/tracing)**.

![An AI agent trace step by step, and the five things to check](/blog/learn-to-read-logs/agent-trace.svg)

Here is a simplified trace of a support agent that never answers:

```json
{"trace":"a91","step":1,"type":"llm","in_tokens":1840,"out_tokens":62,"ms":910,"tool_call":{"name":"search_orders","args":{"customer_id":null}}}
{"trace":"a91","step":2,"type":"tool","name":"search_orders","ms":45,"result":{"error":"customer_id is required"}}
{"trace":"a91","step":3,"type":"llm","in_tokens":1960,"out_tokens":58,"ms":870,"tool_call":{"name":"search_orders","args":{"customer_id":null}}}
{"trace":"a91","step":4,"type":"tool","name":"search_orders","ms":41,"result":{"error":"customer_id is required"}}
{"trace":"a91","step":9,"type":"llm","in_tokens":2410,"out_tokens":1024,"ms":9800,"finish_reason":"length"}
```

What it tells us:

1. **Arguments:** the model calls the tool with `customer_id: null`. It doesn't have the information.
2. **Tool errors:** the tool returns an error *inside* its result. No red HTTP status, so nothing "crashes."
3. **Loops:** the same call comes back, again and again.
4. **finish_reason:** `length` means the answer was **cut off** at the token limit.
5. **Tokens and latency:** input tokens grow every turn, and the last step takes almost 10 seconds.

The fixes: pass the customer ID in the context, validate arguments before calling the tool, cap the number of iterations, and send tool errors to your alerts. This is exactly what [evals](/glossary/evals) measure, at the heart of the [Evals for LLM Apps](/courses/evals-for-llm-apps) course.

## Five mistakes to avoid

1. **Reading only the last line.** Go up to the first error.
2. **Writing secrets or personal data to logs.** API keys, passwords, tokens, emails, patient numbers: mask them at the source.
3. **Pasting raw logs into a chatbot.** Remove keys, tokens and personal data first. Logs are often chattier than you think.
4. **Logging "Error occurred" with no context.** Add the request ID and the useful values.
5. **Leaving DEBUG on everywhere in production.** Noise hides the signal, and storage costs money.

### What you learned

- A log line answers six questions: when, how serious, where, which request, what, with which values.
- The cause is often the **first** error, not the last.
- A request ID ties together every line of one action.
- In Python, read stack traces bottom-up; in JavaScript and Java, top-down.
- VS Code's debugger pauses the program: breakpoints, variables, call stack, and a console to test a hypothesis.
- Structured JSON logs can be filtered in one command.
- An agent trace is read step by step: arguments, tool errors, loops, finish_reason, tokens.

### Exercise

Take the logs from your last project, or run the Python script above. Find the first error with `grep -n -m 1`, then follow its request ID. Write the symptom and the cause in one sentence. If you can't, it's your logs that need work: add a request ID and context, then try again.

Happy investigating, and keep the coffee warm.
