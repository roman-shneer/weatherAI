# Local Intelligent Agent Router with OpenAI Structured Outputs

An interactive, production-safe command-line AI Agent built in Python. This agent utilizes OpenAI's **Structured Outputs** (`client.beta.chat.completions.parse`) to classify user intents, strictly extract execution variables using Pydantic schemas, safely execute local helper tools, and synthesize natural conversational responses.

## 🚀 Key Features

* **Intent Routing:** Automatically classifies user text into predefined routing channels: `WEATHER`, `CALCULATION`, `TIME`, or `UNKNOWN`.
* **Guaranteed Parameter Extraction:** Leverages strict Pydantic validation via OpenAI's Schema Enforcer to isolate arguments (e.g., extracting exact city names or pure mathematical operations) with zero hallucination.
* **Sandbox-Safe Calculator:** Eliminates dangerous production risks of native Python `eval()` by relying on the Abstract Syntax Tree (AST) expression parser `simpleeval`.
* **Data-Grounded Response Generation:** Passes dry, structured JSON variables returned from local functions back into a secondary OpenAI context layer to forge elegant, human-like answers.

## 🛠️ System Architecture

The application handles incoming user inputs by running a linear data routing and transformation process:

1. Intent Classification: The raw user prompt is processed by the OpenAI Structured Outputs API using the IntentDetector Pydantic model. This stage determines the target category (WEATHER, CALCULATION, TIME, or UNKNOWN) and extracts accompanying parameters like city names or math expressions.

2. Logic Branching: A match-case block checks the determined intent route and executes the corresponding safe local function.

3. Local Tool Execution:
    1. get_weather() resolves mock metrics for target cities.
    2. calculator() securely parses math strings via simpleeval.
    3. get_current_time() generates structured date and time snapshots.
    
4. Context Grounding: The raw JSON output from the local function is coupled with the original user query and sent back to the generate_beautiful_answer component.

5. Response Synthesis: OpenAI combines the raw metrics with natural conversational semantics to deliver a factual, friendly, and non-hallucinated response to the user.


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
* **Weather Queries:** *"What is the current temperature in Madrid?"* or *"Is it cold in London?"*
* **Mathematical Actions:** *"Compute 123 * 45 + (12 / 3)"*
* **Time Checks:** *"Can you tell me what time it is?"* or *"What's the current timestamp?"*
* **Termination:** Simply type `exit` in any case format (`Exit`, `EXIT`) to cleanly break out of the script runtime loop.

## 📦 Project Dependencies

* [openai](https://github.com/openai/openai-python) — Official Python client library for API completions.
* [pydantic](https://docs.pydantic.dev/) — Structured data parsing, data validation, and strict formatting definitions.
* [python-dotenv](https://github.com/theofidry/pip-dotenv) — Securely parses `.env` parameters directly into the OS memory space.
* [simpleeval](https://github.com/davedoesdev/python-simpleeval) — Fast, safe evaluation of arithmetic equations without system exploit vectors.