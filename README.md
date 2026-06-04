# Autonomous AI Agent Loop with OpenAI Native Tool Calling & Structured Outputs

An interactive, production-safe command-line AI Agent built in Python. This agent implements a continuous inference loop utilizing OpenAI's **Native Tool Calling** capability to dynamically execute local functions, handle complex sequential reasoning tasks, and parse final responses into a strict Pydantic JSON schema.

## 🚀 Key Features

* **Native Tool Calling:** Exposes local mock utilities directly to the LLM SDK, allowing the model to autonomously select and invoke tools.
* **Sequential Multi-Step Reasoning:** Successfully processes compound user queries by running consecutive execution iterations in a single session.
* **Autonomous Loop Execution:** Continues to cycle dynamically, feeding tool outputs back into the conversation context until all required facts are resolved.
* **Structured Output Compliance:** Formats the final execution state into a reliable, strict Pydantic JSON schema to prevent data hallucinations.
* **Sandbox-Safe Calculator:** Eliminates production vulnerabilities of Python's native `eval()` by executing equations inside a safe `simpleeval` parser.

## 🛠️ System Architecture

The application handles queries by running an iterative, loop-driven pipeline:

1. **Initialization**: Accepts the user query and registers system instructions along with native tool metadata (`tools_definition`).
2. **Autonomous Inference Loop**: Dispatches the history array to OpenAI via `client.chat.completions.create` to evaluate whether external data is missing.
3. **Sequential Tool Execution**: Iterates over requested `tool_calls`, executing local Python modules (`get_weather`, `calculator`, `get_current_time`) using the model-generated arguments.
4. **Context Loopback**: Appends the raw string outcomes back into the live message array under a dedicated `tool` role profile to refresh the model's factual awareness.
5. **Loop Termination**: Aborts the cycle immediately when the LLM returns an iteration payload containing zero function call requests.
6. **Final Schema Parsing**: Executes a concluding `client.beta.chat.completions.parse` call to enforce a structured `AgentFinalResponse` schema containing the full execution log and finished user answer.

## 📋 Prerequisites

* **Python 3.10** or higher installed.
* An active **OpenAI Developer Account** with API credits available.

## 🔧 Installation & Setup

1. **Navigate to your local project directory:**
   ```bash
   cd path/to/your/project
   ```

2. **Establish a clean virtual environment and activate it:**
   ```bash
   # Create environment
   py -m venv .venv

   # Activation (Windows)
   .venv\Scripts\activate

   # Activation (macOS / Linux)
   source .venv/bin/activate
   ```

3. **Install the required verified dependencies:**
   ```bash
   py -m pip install openai pydantic python-dotenv simpleeval
   ```

4. **Configure your environmental secrets:**
   Create a hidden file named `.env` in the root folder of your project workspace:
   ```env
   OPENAI_API_KEY=sk-proj-yourActualSecretKeyGoesHere...
   ```
   > ⚠️ **Security Notice:** Do not upload your `.env` file to public source control systems like GitHub. Ensure it remains referenced inside your local `.gitignore`.

## 💻 Running the Application

Boot up the live, interactive loop via your terminal command prompt:
```bash
py agent.py
```

### Supported Sample Prompts:
* **Single Tool Queries:** *"What is the current temperature in Madrid?"* or *"What's the current time?"*
* **Complex Multi-Step Queries:** *"Find the weather in London right now and multiply that temperature value by 5."*
* **Termination:** Simply type `exit` in any case format (`Exit`, `EXIT`) to cleanly break out of the script runtime loop.

## 📦 Project Dependencies

* [openai](https://github.com) — Official Python client library for API completions.
* [pydantic](https://pydantic.dev) — Structured data parsing, data validation, and strict formatting definitions.
* [python-dotenv](https://github.com) — Securely parses `.env` parameters directly into the OS memory space.
* [simpleeval](https://github.com) — Fast, safe evaluation of arithmetic equations without system exploit vectors.
