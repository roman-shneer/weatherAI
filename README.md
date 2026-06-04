# Autonomous AI Agent Implementations (Native vs Framework-Driven)

This workspace contains two distinct architectures of an autonomous AI Agent built in Python using OpenAI's orchestration engine. The suite features a sandbox-safe environment that executes multi-step tool-calling workflows without data hallucinations.

## 🚀 Repository Content Structure

*   **`agent.py` (Task 1 - Native Loop)**: A pure Python, dependency-free orchestration loop. It manually parses execution streams, detects functional intentions (`tool_calls`), runs calculations via `simpleeval`, and structures the output block back to the caller.
*   **`agent_langgraph.py` (Task 2 - Bonus Framework)**: A framework-driven re-implementation built using **LangGraph**. It replaces manual pipeline coding with a compiled graph state machine engine.

---

## 🛠️ Deep-Dive Architecture Comparisons

### 1. Native Agent Loop Architecture (`agent.py`)
1. **Inference Loop**: Dispatches the context arrays iteratively via `client.chat.completions.create` to evaluate factual completeness.
2. **Tool Execution**: Catches model-generated `tool_calls` payloads and dispatches local actions (`get_weather`, `calculator`, `get_current_time`).
3. **Context Loopback**: Returns tool data under the `tool` role profile arrays to update situational awareness.
4. **Parsing**: Executes a final `client.beta.chat.completions.parse` sweep to capture data execution logs into strict Pydantic JSON schemas.

### 2. LangGraph Framework Architecture (`agent_langgraph.py`)
1. **Graph Compilation**: Bundles the OpenAI execution client and tool arrays inside LangGraph's prebuilt ReAct schema framework.
2. **State Management**: Eliminates manual list array appending by utilizing LangGraph's built-in memory state channel tracking.
3. **Structured Mapping**: Uses `with_structured_output` extensions to format raw telemetry back to the terminal framework automatically.

> **💡 What LangGraph Hid (DOD Requirement):**  
> LangGraph abstracts away the manual `while` execution loops, manual `if/elif` conditional routing based on `tool_calls` validation, and state array message-appending routines inside the graph's memory thread tracking.

---

## 🔧 Installation & Workspace Setup

1. **Establish a clean virtual environment and activate it:**
   ```bash
   py -m venv .venv

   # Activation (Windows)
   .venv\Scripts\activate

   # Activation (macOS / Linux)
   source .venv/bin/activate
   ```

2. **Install the unified project dependency block:**
   ```bash
   py -m pip install -r requirements.txt
   ```

3. **Configure your environmental secrets:**
   Create a file named `.env` in the root folder directory:
   ```env
   OPENAI_API_KEY=sk-proj-yourActualSecretKeyHere...
   ```

---

## 💻 Running the Applications

### Executing Task 1 (Native Engine Loop):
```bash
py agent.py
```

### Executing Task 2 (LangGraph Framework Engine):
```bash
py agent_langgraph.py
```

### Complex Multi-Step Test Prompt (DOD Verification):
```text
"Find the weather in London right now and multiply that temperature value by 5."
```
