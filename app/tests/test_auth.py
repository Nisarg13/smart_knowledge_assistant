from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_register_and_login():
    r = client.post("/auth/register", json={"email": "t@e.com", "password": "secretpw"})
    assert r.status_code == 200
    token = client.post("/auth/login", json={"email": "t@e.com", "password": "secretpw"}).json()["access_token"]
    assert token
