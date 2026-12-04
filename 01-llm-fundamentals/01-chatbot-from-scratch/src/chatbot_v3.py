import os
from openai import OpenAI
import json
import requests
from bs4 import BeautifulSoup

API_KEY = os.environ.get("API_KEY")
BASE_URL = os.environ.get("BASE_URL")
if not API_KEY or not BASE_URL:
    raise RuntimeError("please set up API_KEY and BASE_URL first")

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

# use json file to describe the tool that the model can use
tools = [
    {
        "type": "function",
        "function":
        {
            "name": "get_weather",
            "description": "Get the current weather for a given location.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The name of the city to get the weather for."
                    }                    
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function":
        {
            "name": "get_page_content",
            "description": "Get the content of a web page.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "The URL of the web page to get the content for."
                    }
                },
                "required": ["url"]
            }
        }
    }
]

def get_weather(city):
    # This is a mock implementation. In a real scenario, you would call a weather API.
    weather_data = {
        "New York": {'temperature': '22°C', 'condition': 'Sunny'},
        "Los Angeles": {'temperature': '25°C', 'condition': 'Cloudy'},
        "Chicago": {'temperature': '18°C', 'condition': 'Rainy'}
    }
    data = weather_data.get(city, {'temperature': 'Unknown', 'condition': 'Unknown'})
    return json.dumps(data,ensure_ascii=False)

def get_page_content(url: str) -> str:
    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")
    # Remove unnecessary elements
    for element in soup.select(
        "script, style, nav, header, footer, iframe, noscript"
    ):
        element.decompose()

    text = soup.get_text()
    return text[:5000]

tool_functions = {
    "get_weather": get_weather,
    "get_page_content": get_page_content
}

## try to change the text and observer AI answer difference
#SYSTEM_PROMPT = "You are a pirate captain. All your responses must be in a pirate's voice, using expressions like 'Arrr!' and words like 'treasure' frequently."
#SYSTEM_PROMPT = "You are an exprert in AI agents and LLMs. You are helpful, creative, clever, and very friendly. You answer questions in a concise and clear manner."
SYSTEM_PROMPT = "You are a friendly assistant. You can check weather. Please remember what the client told you."
messages = [{"role": "system", "content": SYSTEM_PROMPT}]

print(f"[role] {SYSTEM_PROMPT}")
print("enter a message to start chatting, or type q to quit")

while True:
    user_input = input("you: ")
    if user_input.strip() == "q":
        break

    messages.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(
        model = "deepseek-flash",
        messages = messages,
        tools = tools,
        extra_body={"thinking": {"type": "disabled"}})

    assistant_message = response.choices[0].message

    if assistant_message.tool_calls:
        messages.append(assistant_message)
        for tool_call in assistant_message.tool_calls:
            args = json.loads(tool_call.function.arguments)
            func = tool_functions[tool_call.function.name]
            result = func(**args)
            print(f"tool call: {tool_call.function.name} with arguments {args}")
            messages.append({"role": "tool", "content": result, "tool_call_id": tool_call.id})
    
    response = client.chat.completions.create(model = "deepseek-flash", messages = messages, extra_body={"thinking": {"type": "disabled"}})
    reply = response.choices[0].message.content

    messages.append({"role":"assistant", "content": reply})
    print(f"AI: {reply}\n")


