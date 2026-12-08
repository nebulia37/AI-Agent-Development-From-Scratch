import os
from typing import TypedDict

from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

llm = ChatOpenAI(
    base_url ="https://api.deepseek.com/v1",
    model="deepseek-flash",
    api_key=os.environ["API_KEY"],
)

class State(TypedDict):
    topic: str
    draft: str
    feedback: str
    approved: bool

def write_email(state: State) -> dict:
    if state.get("feedback"):
        prompt = (
            f"下面是上一版邮件草稿：\n{state['draft']}\n\n"
            f"修改意见：{state['feedback']}\n\n"
            "请基于上面的草稿和意见改写，要求 3 句话以内。"
        )
    else:
        # 首次生成
        prompt = f"写一封简短的邮件，主题：{state['topic']}。要求：3 句话以内。"
    resp = llm.invoke(prompt)
    return {"draft": resp.content}

def human_review(state: State) ->dict:
    decision = interrupt({"draft": state["draft"]})
    if decision == "approve":
        return {"approved": True}
    return {"feedback": decision, "approved": False}

def route_after_review(state: State) -> str:
    return END if state["approved"] else "write_email"

builder = StateGraph(State)
builder.add_node("write_email", write_email)
builder.add_node("human_review", human_review)

builder.add_edge(START, "write_email")
builder.add_edge("write_email", "human_review")
builder.add_conditional_edges("human_review", route_after_review)

graph = builder.compile(checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "email-1"}}

result = graph.invoke({"topic": "Happy weenkend for the team"}, config=config)
print("====first draft====")
print(result["__interrupt__"][0].value["draft"])

# 模拟人工反馈，要求改口语化
result = graph.invoke(Command(resume="太正式了，改得更口语化、更轻松"), config=config)
print("\n=== 第二版草稿（按反馈重写）===")
print(result["__interrupt__"][0].value["draft"])

result = graph.invoke(Command(resume="approve"),config=config)
print("\n===approved, final email===")
print(result["draft"])
