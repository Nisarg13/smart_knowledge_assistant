import io
import re
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def _auth_header():
    client.post("/auth/register", json={"email": "u@e.com", "password": "secretpw"})
    token = client.post("/auth/login", json={"email": "u@e.com", "password": "secretpw"}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_upload_pdf_stub(monkeypatch, tmp_path):
    # 1) stub celery .delay
    class DummyAsync:
        id = "job-1"
    monkeypatch.setattr(
        "app.background.tasks.create_embeddings_task.delay",
        lambda *a, **k: DummyAsync()
    )

    # 2) stub save_upload to avoid writing to real disk, capture user_id, and force a known doc_id
    captured = {}
    def fake_save_upload(file, user_id: str) -> str:
        captured["user_id"] = user_id
        # Force a stable name: abcd-1234.pdf  -> document_id == "abcd-1234"
        fake_path = tmp_path / user_id / "abcd-1234.pdf"
        fake_path.parent.mkdir(parents=True, exist_ok=True)
        fake_path.write_bytes(b"stub")
        return str(fake_path)

    monkeypatch.setattr("app.services.file_service.save_upload", fake_save_upload)

    # 3) call the API
    pdf_bytes = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
    files = {"file": ("dummy.pdf", io.BytesIO(pdf_bytes), "application/pdf")}
    r = client.post("/kb/upload", headers=_auth_header(), files=files)

    # 4) assertions: status + payload shape + values
    assert r.status_code == 200, r.text
    data = r.json()
    # Required keys
    assert set(data.keys()) == {"job_id", "filename", "document_id"}
    # Values
    assert data["job_id"] == "job-1"
    assert data["filename"] == "dummy.pdf"

