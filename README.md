# Weather Agent: Native Loop vs LangGraph

The same tool-calling agent implemented twice in Python. One version runs the
orchestration loop by hand, with no agent framework. The other uses LangGraph.
The point of the repository is the comparison: what the framework takes over,
and what you have to write yourself without it.

Both versions answer questions that need live data and arithmetic, for
example: "Find the weather in London right now and multiply that temperature
value by 5." The model decides which tools to call, the code executes them
locally, and the result comes back as a structured Pydantic object rather
than free-form text.

## Files

- `agent.py` — hand-written loop, no agent framework
- `agent_langgraph.py` — the same behaviour built on LangGraph

## Tools

Both implementations expose the same three tools to the model:

- `get_weather` — current weather for a city
- `calculator` — arithmetic, evaluated with `simpleeval` instead of `eval`
- `get_current_time` — current time

## How the native version works

`agent.py` does everything explicitly:

1. Sends the conversation to `client.chat.completions.create` with the tool
   definitions attached.
2. Checks the response for `tool_calls`. If there are none, the model is done.
3. Dispatches each call to the matching local function.
4. Appends the results to the message list with the `tool` role and goes back
   to step 1.
5. Once the model stops asking for tools, runs
   `client.beta.chat.completions.parse` to get the final answer validated
   against a Pydantic schema.

The loop, the routing and the message bookkeeping are all visible in the code.

## How the LangGraph version works

`agent_langgraph.py` builds the same agent from LangGraph's prebuilt ReAct
graph. The loop and the conditional routing become graph edges, conversation
state is kept by the graph instead of a list you append to, and
`with_structured_output` replaces the explicit parse call.

## What the framework hides

| Concern | Native | LangGraph |
| --- | --- | --- |
| Execution loop | `while` loop in your code | Graph traversal |
| Routing on `tool_calls` | Manual `if` checks | Conditional edges |
| Conversation state | List you append to | Managed state channel |
| Structured output | Explicit `parse` call with a schema | `with_structured_output` |

The native version is longer but has no hidden behaviour: every message sent
to the model is one you put there. The LangGraph version is shorter and gives
you checkpointing and streaming for free, at the cost of debugging through
the framework when something goes wrong.

## Setup

```bash
python -m venv .venv
```

Activate it: `.venv\Scripts\activate` on Windows,
`source .venv/bin/activate` on macOS and Linux.

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=sk-...
```

## Running

```bash
python agent.py
python agent_langgraph.py
```

Both run the same multi-step prompt: fetch the current temperature in London,
then multiply it by five. That requires two tool calls in sequence, with the
result of the first feeding the second, which is the part worth watching in
the native loop.
