import os
import subprocess

from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.deepseek import DeepSeekProvider

API_KEY=os.environ.get("API_KEY")
if not API_KEY:
    raise RuntimeError("please set up environment variable API_KEY first")

model = OpenAIChatModel(
    'deepseek-flash',
    provider = DeepSeekProvider(api_key=API_KEY)
)

agent = Agent(
    model,
    instructions="你是一个编程助手。你可以读写文件和执行命令来帮用户完成编程任务。\n"
                 "工作流程：先理解需求，写代码，然后运行验证。如果有错误就修复并重新运行，直到确认正确。",
)

@agent.tool_plain
def read_file(path: str)->str:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return f"error: file {path} not exist"

@agent.tool_plain
def write_file(path: str, content: str) -> str:
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return f"written to {path}"

@agent.tool_plain
def run_command(command: str) ->str:
    try:
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, errors="replace",timeout=10
        )
        output=result.stdout
        if result.returncode != 0:
            output += f"\n[error] {result.stderr}"
        return output or "no output"
    except subprocess.TimeoutExpired:
        return "[error] commandline excute time out"

# start agent
# message_history retain context through loops, let the agent remember what he did before
history = []
print("coding agnet started, input task to start, input q to exit\n")

while True:
    user_input=input("you: ")
    if user_input.strip() == "q":
        break
    
    # run_sync run internal agent loop: call the model, excute tool, feed the result back into the content, and repeat until 
    result = agent.run_sync(user_input, message_history=history)
    history = result.all_messages()
    print(f"AI: {result.output}\n")