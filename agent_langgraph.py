import os
from typing import Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from simpleeval import simple_eval

# LangChain / LangGraph imports
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent

# Load environment variables
load_dotenv()

# =====================================================================
# 1. DEFINE SAME TOOLS (Using LangChain's @tool decorator)
# =====================================================================
@tool
def get_weather(city: str) -> str:
    """Get current weather metrics for a city."""
    city_lower = city.lower().strip()
    
    # Strictly define our mock database mapping
    mock_weather_database = {
        "london": "temperature: 15, unit: C",
        "madrid": "temperature: 30, unit: C"
    }
    
    # Check if the city explicitly exists in our records
    if city_lower in mock_weather_database:
        return mock_weather_database[city_lower]
        
    # Return a structured error string so the LLM knows the data is missing
    return f"Error: City '{city}' not found in the weather service records."

@tool
def calculator(expr: str) -> str:
    """Safely evaluate arithmetic expressions (e.g. '15 * 5')."""
    try:
        return f"result: {float(simple_eval(expr))}"
    except Exception as e:
        return f"error: {str(e)}"

@tool
def get_current_time() -> str:
    """Get the current formatted date and time snapshot."""
    from datetime import datetime
    return f"time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

tools = [get_weather, calculator, get_current_time]

# =====================================================================
# 2. DEFINE RESPONSE SCHEMA FOR STRUCTURED OUTPUT
# =====================================================================
class AgentFinalResponse(BaseModel):
    execution_log: list[str] = Field(description="Internal log steps taken during tool execution.")
    final_answer: str = Field(description="The final comprehensive text answering the user query.")

# =====================================================================
# 3. INITIALIZE MODEL AND AGENT
# =====================================================================
# Initialize LLM with strict structured output routing
model = ChatOpenAI(model="gpt-4o", temperature=0)
structured_model = model.with_structured_output(AgentFinalResponse)

# Compile LangGraph ReAct Agent
agent_executor = create_agent(model, tools)

def run_langgraph_agent(user_prompt: str) -> AgentFinalResponse:
    """Executes the autonomous graph loop and returns parsed structured output."""
    print(f"🚀 [LangGraph] Executing workflow for: '{user_prompt}'")
    
    # Run the compiled graph state machine
    inputs = {"messages": [("user", user_prompt)]}
    result_state = agent_executor.invoke(inputs)
    
    # Format the entire execution history into the requested Pydantic schema
    final_structured_result = structured_model.invoke(result_state["messages"])
    return final_structured_result

def run_interactive_loop():
    while True:
        user_input = input("👤 Enter prompt: ").strip()
        if user_input.lower() == "exit":
            print("🚪 Exiting the loop. Goodbye!")
            break
        if not user_input:
            print("⚠️ Prompt cannot be empty. Please try again.\n")
            continue  
        
        agent_output = run_langgraph_agent(user_input)
    
        print("\n================== DOD VALID JSON SCHEMA OUTPUT ==================")
        print(agent_output.model_dump_json(indent=2))


# =====================================================================
# RUN THE AGENT
# =====================================================================
if __name__ == "__main__":
   run_interactive_loop()
