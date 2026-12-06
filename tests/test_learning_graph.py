from yan_ai_agent_python.graphs.learning_graph import build_learning_graph


def test_learning_graph_executes_a_complete_path() -> None:
    graph = build_learning_graph()

    result = graph.invoke({"message": "hello"})

    assert result == {"message": "LangGraph received: hello"}
