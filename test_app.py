# Arquivo: test_app.py
from app import app


def test_health_endpoint():
    client = app.test_client()
    resp = client.get("/health")
    assert resp.status_code == 200
    dados = resp.get_json()
    assert dados["status"] == "ok"
    # Falha proposital para validar a barreira de CI
    assert dados["aluno_id"] == "aluno-0000"
