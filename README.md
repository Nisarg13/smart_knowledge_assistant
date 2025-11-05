# Smart Knowledge Assistant

This is a FastAPI-based application that allows you to upload files, generate embeddings in the background, and query them using natural language.

---

## 🚀 How to Run the Project

### 1️⃣ Clone the repository
```bash
git clone <repo-url>
cd smart_knowledge_assistant
```

### 2️⃣ Create and activate a virtual environment
```bash
python -m venv venv
source venv/bin/activate       # For Linux/Mac
venv\Scripts\activate        # For Windows
```

### 3️⃣ Install dependencies
```bash
pip install -r requirements.txt
```

### 4️⃣ Create a `.env` file
Add required environment variables:
```bash
APP_NAME=smart-knowledge-assistant
SECRET_KEY="Your Secret Key"
ACCESS_TOKEN_EXPIRE_MINUTES=60
ENV=dev
UPLOAD_DIR=uploads
FAISS_DIR=storage/faiss
VECTOR_BACKEND=faiss
REDIS_URL=redis://localhost:6379/0
GOOGLE_CLIENT_ID="Your Client ID"
GEMINI_API_KEY="Your API Key"
GEMINI_MODEL=gemini-2.5-flash
EMBEDDING_MODEL=models/text-embedding-004
GOOGLE_ALLOWED_AUDIENCES=["Your Client ID"]
```

### 5️⃣ Start Redis
```bash
sudo service redis-server start
```

### 6️⃣ Run Celery worker
```bash
celery -A app.background.tasks.celery_app worker --loglevel=INFO --concurrency=2 --pool=solo
```

### 7️⃣ Run FastAPI app
```bash
uvicorn app.main:app --reload
```

### 8️⃣ Open Swagger UI
Visit [http://localhost:8000/docs](http://localhost:8000/docs)

---

## ✅ Run Tests
```bash
pytest -v
```
