from fastapi import APIRouter, Request

router = APIRouter(prefix="/health", tags=["health"])

@router.get("/")
def health():
    return {"status": "ok"}

@router.get("/whoami")
async def whoami(req: Request):
    return {"authorization": req.headers.get("authorization")}