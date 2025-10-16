# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

from .settings import settings
from .routers import spots, recommend, itinerary, users  # <— 匯入路由

app = FastAPI(title="Smart Travel API", version="1.0.0")

# CORS
allow_origins = (
    settings.allowed_origins.split(",") if settings.allowed_origins else ["*"]
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 安全標頭（簡易）
class SecurityHeaders(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        resp = await call_next(request)
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["X-XSS-Protection"] = "1; mode=block"
        resp.headers["Referrer-Policy"] = "no-referrer"
        resp.headers["Permissions-Policy"] = "geolocation=(), microphone=()"
        return resp

app.add_middleware(SecurityHeaders)

# ----- 註冊路由 -----
app.include_router(spots.router)
app.include_router(recommend.router)
app.include_router(itinerary.router)
app.include_router(users.router)

# 健康檢查
@app.get("/health", tags=["system"])
def health():
    return "ok"
