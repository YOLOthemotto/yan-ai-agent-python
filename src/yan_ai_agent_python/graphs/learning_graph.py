from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class LearningState(TypedDict):
    message: str


def echo_node(state: LearningState) -> LearningState:
    return {"message": f"LangGraph received: {state['message']}"}


def build_learning_graph():
    graph_builder = StateGraph(LearningState)
    graph_builder.add_node("echo", echo_node)
    graph_builder.add_edge(START, "echo")
    graph_builder.add_edge("echo", END)
    return graph_builder.compile()
