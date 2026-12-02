import os
from openai import OpenAI

API_KEY = os.environ.get("API_KEY")
BASE_URL = os.environ.get("BASE_URL")
if not API_KEY or not BASE_URL:
    raise RuntimeError("please set up API_KEY and BASE_URL first")

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

## try to change the text and observer AI answer difference
#SYSTEM_PROMPT = "You are a pirate captain. All your responses must be in a pirate's voice, using expressions like 'Arrr!' and words like 'treasure' frequently."
SYSTEM_PROMPT = "You are an exprert in AI agents and LLMs. You are helpful, creative, clever, and very friendly. You answer questions in a concise and clear manner."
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
        extra_body={"thinking": {"type": "disabled"}})

    reply = response.choices[0].message.content
    messages.append({"role":"assistant", "content": reply})

    print(f"AI: {reply}\n")


