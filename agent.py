import os
import json
from typing import List
from openai import OpenAI
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from simpleeval import simple_eval

# Load environmental variables
load_dotenv()
client = OpenAI()

# =====================================================================
# 1. DEFINE MOCK TOOLS 
# =====================================================================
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

def calculator(expr: str) -> str:
    try:
        return json.dumps({"result": float(simple_eval(expr))})
    except Exception as e:
        return json.dumps({"error": str(e)})

def get_current_time() -> str:
    from datetime import datetime
    return json.dumps({"time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})

# Map string names to the actual python functions
AVAILABLE_TOOLS = {
    "get_weather": get_weather,
    "calculator": calculator,
    "get_current_time": get_current_time
}

# Native Tool Definitions passed directly to OpenAI
tools_definition = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather metrics for a city.",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string", "description": "The city name"}},
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Safely evaluate arithmetic expressions (e.g. '15 * 5').",
            "parameters": {
                "type": "object",
                "properties": {"expr": {"type": "string", "description": "Math expression"}},
                "required": ["expr"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current formatted date and time snapshot.",
            "parameters": {"type": "object", "properties": {}},
        },
    }
]

# =====================================================================
# 2. RESPONSE SCHEMA FOR STRUCTURED OUTPUT 
# =====================================================================
class AgentFinalResponse(BaseModel):
    execution_log: List[str] = Field(description="Step-by-step log of actions and tool executions performed during the cycle.")
    final_answer: str = Field(description="The comprehensive final text answering the user query perfectly based on tool metrics.")

# =====================================================================
# 3. AGENT TOOL CALLING LOOP
# =====================================================================
def run_agent_loop(user_prompt: str):
    messages = [
        {
            "role": "system", 
            "content": "You are an autonomous AI Agent. Use provided tools sequentially to solve the user's request. Do not guess facts, always call a tool if data is missing."
        },
        {"role": "user", "content": user_prompt}
    ]
    
    max_iterations = 5  # Guardrail against infinite loops
    
    # Start the execution cycle
    for iteration in range(max_iterations):
        print(f"🔄 [LOG] Iteration {iteration + 1}: Querying LLM...")
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            tools=tools_definition,
            tool_choice="auto"
        )
        
        response_message = response.choices[0].message
        messages.append(response_message)
        
        # Check if the LLM requested any tool calls
        tool_calls = response_message.tool_calls
        if not tool_calls:
            print("🏁 [LOG] No more tool calls requested. Breaking inference cycle.")
            break
            
        # Execute tools sequentially (Requirement: Multiple sequential tool calls work)
        for tool_call in tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments)
            
            print(f"🛠️  [LOG] Tool Execution Requested: '{func_name}' with args: {func_args}")
            
            # Run the matching tool
            if func_name in AVAILABLE_TOOLS:
                tool_output = AVAILABLE_TOOLS[func_name](**func_args)
            else:
                tool_output = json.dumps({"error": f"Tool '{func_name}' not found."})
                
            print(f"📦 [LOG] Tool Response Received: {tool_output}")
            
            # Feed the execution result back to the LLM context
            messages.append({
                "tool_call_id": tool_call.id,
                "role": "tool",
                "name": func_name,
                "content": tool_output,
            })

    # =====================================================================
    # 4. PARSE INTO RESPONSE SCHEMA
    # =====================================================================
    print("\n🔒 [LOG] Formatting final context layer into strict Pydantic JSON Schema...")
    structured_completion = client.beta.chat.completions.parse(
        model="gpt-4o",
        messages=messages,
        response_format=AgentFinalResponse,
    )
    
    return structured_completion.choices[0].message.parsed

def run_interactive_loop():
    while True:
        user_input = input("👤 Enter prompt: ").strip()
        if user_input.lower() == "exit":
            print("🚪 Exiting the loop. Goodbye!")
            break
        if not user_input:
            print("⚠️ Prompt cannot be empty. Please try again.\n")
            continue  
        
        agent_output = run_agent_loop(user_input)
    
        print("\n================== DOD VALID JSON SCHEMA OUTPUT ==================")
        print(agent_output.model_dump_json(indent=2))

        
            
# =====================================================================
# RUN THE AGENT WRAPPER WITH MULTI-STEP PROMPT
# =====================================================================
if __name__ == "__main__":    
    run_interactive_loop()