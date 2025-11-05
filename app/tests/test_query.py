from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def _auth_header():
    client.post("/auth/register", json={"email": "q@e.com", "password": "secretpw"})
    token = client.post("/auth/login", json={"email": "q@e.com", "password": "secretpw"}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_history_empty():
    r = client.get("/rag/history", headers=_auth_header())
    assert r.status_code == 200
    assert r.json() == []
