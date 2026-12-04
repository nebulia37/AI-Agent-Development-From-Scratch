import json
import os
import subprocess
from openai import OpenAI

API_KEY = os.environ.get("API_KEY")
BASE_URL = os.environ.get("BASE_URL")

if not API_KEY or not BASE_URL:
    raise RuntimeError("please set up API_KEY and BASE_URL first")

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

# tool discription in json format
tools = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read the content of a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string","description": "The path to the file to read."
                    }
                },
                "required": ["file_path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content to a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string","description": "The path to the file to write."
                    },
                    "content": {
                        "type": "string","description": "The content to write to the file."
                    }
                },
                "required": ["file_path", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "execute_command",
            "description": "Execute a shell command and return the result.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string","description": "The shell command to execute."
                    }
                },
                "required": ["command"]
            }
        }
    }
]

# tool implementations
def read_file(file_path):
    try:
        with open(file_path, 'r') as file:
            return file.read()
    except FileNotFoundError:
        return "File not found."

def write_file(file_path, content):
    with open(file_path, 'w') as file:
        file.write(content)
    return f"Content written to file: {file_path}"

def execute_command(command):
    try:
        result = subprocess.run(command, shell=True, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        output = result.stdout.decode('utf-8')
        # shell: return 0 means sucess, non-zero means failure, so we can check the return code to determine if the command was successful
        if result.returncode != 0:
            return f"Command failed with error: {result.stderr.decode('utf-8')}"
        return output or "Command executed successfully without output."
    except subprocess.TimeoutExpired:
        return "Command timed out."

tool_functions = {
    "read_file": read_file,
    "write_file": write_file,
    "execute_command": execute_command
}   

## agent implementation
SYSTEM_PROMPT = """You are a coding agent that can read and write files, and execute shell commands. workflow: understand the user's request, write the code and test it. If you encounter any issues, try to resolve them until the task is completed successfully. You can also call multiple tools in sequence if needed. """

messages = [{"role": "system", "content": SYSTEM_PROMPT}]
print("coding agent is started, enter a message to start chatting, or type q to quit")

while True: 
    user_input = input("you: ")
    if user_input.lower() == 'q':
        break
    messages.append({"role": "user", "content": user_input})
    
    while True:
        response = client.chat.completions.create(
            model = "deepseek-flash",
            messages = messages,
            tools = tools,
            extra_body ={"reasoning_effort": "high"}
        )
        assistant_message = response.choices[0].message

        # no matter if the assistant message has tool calls or not, we always append it to the messages
        messages.append(assistant_message)

        # assistant message has both txt and tool calls, what the model say will show fisrt
        if assistant_message.content:
            print(f"AI: {assistant_message.content}\n")

        # if the model has no tool calls, we break the loop and wait for the next user input
        if not assistant_message.tool_calls:
            break

        # modle can request multiple tool calls, we will handle them one by one
        for tool_call in assistant_message.tool_calls:
            args = json.loads(tool_call.function.arguments)
            func = tool_functions[tool_call.function.name]
            result = func(**args)
            print(f"tool {tool_call.function.name}({args})")
            print(f"tool result: {result[:200]}")
            messages.append({"role": "tool", "content": result, "tool_call_id": tool_call.id})
        


        
    