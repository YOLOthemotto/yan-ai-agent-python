from fastapi.testclient import TestClient

from yan_ai_agent_python.main import app


def test_health_check() -> None:
    response = TestClient(app).get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "application": "yan-ai-agent-python"}


def test_scalar_reference_is_available_at_docs_route() -> None:
    response = TestClient(app).get("/docs")

    assert response.status_code == 200
    assert "Scalar" in response.text
