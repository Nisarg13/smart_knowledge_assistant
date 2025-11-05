from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.cors import CORSMiddleware
from app.routes import auth_routes, kb_routes, query_routes, health_routes

app = FastAPI(title="Smart Knowledge Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def catch_exceptions_middleware(request: Request, call_next):
    try:
        return await call_next(request)
    except Exception as e:
        return JSONResponse(status_code=500, content={"detail": str(e)})

app.include_router(health_routes.router)
app.include_router(auth_routes.router)
app.include_router(kb_routes.router)
app.include_router(query_routes.router)
