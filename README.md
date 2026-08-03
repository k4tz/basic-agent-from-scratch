# Simple Agent (from scratch)

A minimal AI agent built with no frameworks — just Python, `requests`, and a
locally running LLM via [llama-server](https://github.com/ggml-org/llama.cpp).
The goal is to see the raw mechanics of an "agent" before reaching for
LangChain, LlamaIndex, or similar.

## What an agent actually is

An agent is just a loop:

1. Send the model a system prompt + a list of tools it's allowed to use
2. The model replies with either plain text, or "call tool X with args Y"
3. **You** (the code) execute tool X for real and get a result
4. Feed that result back into the conversation as a new message
5. Repeat until the model replies with plain text instead of a tool call

That's it — no hidden intelligence in the loop, just the model deciding when
it has enough information to stop.

## Requirements

- Python 3.8+
- A running `llama-server` instance with a tool-calling-capable model
  (e.g. Qwen2.5-Instruct, Llama-3.1-Instruct, Hermes-3)

Start the server with `--jinja` — this is required for reliable tool-call
parsing:

```bash
llama-server -m your-model.gguf -c 8192 --port 8080 --jinja
```

Sanity check it's alive:

```bash
curl http://localhost:8080/v1/chat/completions -d '{"messages":[{"role":"user","content":"hi"}]}'
```

Install requirements

```bash
pip install -r requirements.txt
```

## Running the agent

```bash
python app/agent.py
```

This asks a fixed question to the model: *"What's the weather in Delhi, and what is 23 * 17 + 5?"*
Watch the console — you'll see each turn of the loop, including tool calls
and their results, before the final answer is printed.

## How the code is structured

| Piece | What it does |
|---|---|
| `TOOLS_SCHEMA` | JSON schema describing available tools to the **model** |
| `AVAILABLE_FUNCTIONS` | Dict mapping tool names to real Python functions the **code** executes |
| `call_llm()` | Sends the full conversation + tools to llama-server, returns the model's message |
| `run_agent()` | The loop: call model → check for `tool_calls` → execute → append result → repeat |

### Key things to notice

- **The model never executes anything.** It only requests a tool call; your
  code decides whether and how to run it. This separation is the entire
  security model of agentic systems.
- **There's no memory between requests.** Every call to `call_llm()` resends
  the *entire* message history. This is why context length becomes a real
  constraint once an agent starts doing a lot of tool calls.
- **`tool_call_id` matters.** Tool results are matched back to their request
  by this ID — important once a model starts making multiple tool calls in
  one turn (parallel tool calls).

## Extending functionality

Natural next steps for the loop:

- Add a real API-backed tool (web search, a database query, etc.)
- Add a "memory" tool so the agent can persist notes across turns
- Let the agent call itself recursively to break down sub-tasks
- Swap the manual loop for a framework (LangChain, LlamaIndex, etc.)
- Build a production ready agent

## Known rough edges/issues

- Some local models aren't reliable at emitting proper `tool_calls` and will
  instead guess an answer in plain text — that's a model limitation, not a
  bug in this code.
- Without `--jinja`, tool-calling support on llama-server can silently
  degrade or break entirely.