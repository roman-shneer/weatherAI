import os
from openai import OpenAI
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from typing import List, Literal
from simpleeval import simple_eval
# Load key from .env file
load_dotenv()
client = OpenAI()

# =====================================================================
# 1. DEFINE INTENT CLASSIFICATION SCHEMA
# =====================================================================
class IntentDetector(BaseModel):
    intent: Literal["weather", "calculation", "time", "unknown"] = Field(
        description="The category that best describes the user's intent. Choose 'unknown' if it does not fit the others."
    )
    extracted_argument: str = Field(
        description="Extract the main target if applicable: city name for weather, math expression for calculation, or empty string."
    )

# =====================================================================
# Function Creates Final Answer
# =====================================================================
def generate_beautiful_answer(user_prompt: str, api_raw_data: str) -> str:
    """Takes the original user query and raw API metrics, then formats a natural, 

    friendly response using OpenAI.
    """
    
    # Constructing a targeted prompt that feeds facts directly into the context
    system_instruction = (
        "You are a helpful and polite assistant. Your job is to take raw data from an API "
        "and format a beautiful, natural, and friendly response for the user. "
        "Answer the user's question directly, accurately using ONLY the provided facts. "
        "Keep it concise, engaging, and professional."
    )
    
    # We pass the analytical data separately inside the user messages context
    completion = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_instruction},
            {
                "role": "user", 
                "content": f"User question: '{user_prompt}'\nRaw API Data: {api_raw_data}"
            }
        ]
    )
    
    # Extract the clean string text response
    beautiful_answer = completion.choices[0].message.content
    return beautiful_answer


# =====================================================================
# Function Weather API Call (Mock)
# =====================================================================
def get_weather(city):
    """Mock function to simulate fetching weather data for a given city."""
    # In a real implementation, this would call an actual weather API.
    lower_city = city.lower()
    mock_weather_data = {
        "madrid": 30,
        "new york": 18,
        "london": 15
    }
    return {
        "city":city,
        "temp_c": mock_weather_data.get(lower_city, "N/A")
    }    

# =====================================================================
# Function calculator
# =====================================================================
def calculator(expr: str):
    """A perfectly safe mathematical calculator that replaces dangerous eval()."""
    try:
        # Evaluates only numbers, simple operators (+, -, *, /) and functions
        result = simple_eval(expr)
        return {
            "expression": expr,
            "result": result
        }
    except Exception as e:
        return f"Error evaluating expression: {str(e)}"


# =====================================================================
# Function time
# =====================================================================
def get_current_time():
    """Mock function to simulate getting the current time."""
    from datetime import datetime
    return {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

# =====================================================================
# 2. DETECT INTENT FUNCTION
# =====================================================================
def detect_prompt_intent(prompt_message: str) -> IntentDetector:
    """Classifies the prompt intent into one of the predefined categories."""
    completion = client.beta.chat.completions.parse(
        model="gpt-4o",
        messages=[
            {
                "role": "system", 
                "content": "You are a routing supervisor. Classify the user prompt into exactly one category."
            },
            {
                "role": "user", 
                "content": prompt_message
            }
        ],
        response_format=IntentDetector,
    )
    return completion.choices[0].message.parsed
# =====================================================================
# 3. RUN LOOP
# =====================================================================
def run_interactive_loop():
    while True:
        user_input = input("👤 Enter prompt: ").strip()
        if user_input.lower() == "exit":
            print("🚪 Exiting the loop. Goodbye!")
            break
        if not user_input:
            print("⚠️ Prompt cannot be empty. Please try again.\n")
            continue  # ИСПРАВЛЕНО: 'continued' -> 'continue'

        print(f"Got prompt: '{user_input}'")
        print("🤖 Analyzing intent...")
        try:
            result = detect_prompt_intent(user_input)
            
            route = result.intent.upper()
            print(f"🎯 Detected Route: {route}")
            if result.extracted_argument:
                print(f"📦 Argument: '{result.extracted_argument}'")
            print() 
            
            final_answer = "Sorry, I couldn't understand your request. Please try rephrasing it."  
            
            ### WEATHER
            if route == 'WEATHER' and result.extracted_argument:
                print("🔍 Extracting weather variables...")                
                print(f"🏙️ Extracted City: '{result.extracted_argument}'\n")  # ИСПРАВЛЕНО: '{{' -> '{'
                weather_info = get_weather(result.extracted_argument)
                print(f"🌤️ Weather Info for {result.extracted_argument}: {weather_info}")
                final_answer = generate_beautiful_answer(user_input, str(weather_info))

            ### TIME
            if route == 'TIME':
                print("⏰ Time-related intent detected. No variables to extract.\n")
                get_time = get_current_time()
                print(f"🕒 Current Time: {get_time}\n")
                final_answer = generate_beautiful_answer(user_input, str(get_time))                

            ### CALCULATION
            if route == 'CALCULATION' and result.extracted_argument:
                print("🧮 Extraction for calculation intent.\n")
                print(f"📐 Extracted Expression: '{result.extracted_argument}'\n")
                calc_result = calculator(result.extracted_argument)
                print(f"📊 Calculation Result: {calc_result}\n")
                final_answer = generate_beautiful_answer(user_input, str(calc_result))

            print(f"💬 Final Answer: {final_answer}\n" + "-"*40 + "\n")

        except Exception as e:
            print(f"💥 Error: {str(e)}\n")
#====================================================================
if __name__ == "__main__":
    print("=== Please write prompts (type 'exit' to quit) ===\n")
    run_interactive_loop()
