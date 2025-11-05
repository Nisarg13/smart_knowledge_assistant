from fastapi import APIRouter, Depends, HTTPException
from app.deps import get_current_user_with_role, require_admin
from app.models.query import QueryIn, QueryOut, SourceChunk
from app.services.retriever_service import retrieve_and_answer
from app.services.history_service import add_history, get_history, get_all_history
from app.utils.usage_limiter import limiter
from app.utils.guardrails import is_offensive, sanitize

router = APIRouter(prefix="/rag", tags=["rag"])

DAILY_LIMIT_USER = 20
DAILY_LIMIT_ADMIN = 10000

@router.post("/query", response_model=QueryOut)
async def query(body: QueryIn, ident = Depends(get_current_user_with_role)):
    user_id = ident["id"]
    role = ident["role"]

    if is_offensive(body.question):
        raise HTTPException(status_code=400, detail="Offensive content detected in query.")

    limit = DAILY_LIMIT_ADMIN if role == "admin" else DAILY_LIMIT_USER
    allowed, _ = limiter.increment_and_check(user_id, limit)
    if not allowed:
        raise HTTPException(status_code=429, detail=f"Daily limit reached ({limit} requests). Try tomorrow.")

    answer, sources = retrieve_and_answer(
        user_id, body.question, top_k=body.top_k, document_id=body.document_id
    )
    safe_answer = sanitize(answer)
    add_history(user_id, body.question, safe_answer)

    return QueryOut(
        answer=safe_answer,
        sources=[SourceChunk(text=s[0], score=s[1]) for s in sources]
    )

@router.get("/history")
async def history(ident = Depends(get_current_user_with_role)):
    return get_history(ident["id"])

@router.get("/admin/history")
async def admin_history(_ = Depends(require_admin)):
    return get_all_history()
