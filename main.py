"""
मंडी मित्र — FastAPI Backend v2
Serves frontend HTML + backend API — all in one Railway deployment
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
from pathlib import Path
import uvicorn

from database import init_db
from routes import prices, users, mandis

# ✅ FIX: index.html same folder mein hai jahan main.py hai
BASE_DIR = Path(__file__).parent

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(
    title="मंडी मित्र API",
    description="Real-time mandi prices for Indian farmers",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── API ROUTES (register BEFORE static mount) ──────────────
app.include_router(prices.router, prefix="/prices", tags=["Prices"])
app.include_router(users.router,  prefix="/users",  tags=["Users"])
app.include_router(mandis.router, prefix="/mandis", tags=["Mandis"])

@app.get("/health")
def health():
    return {"status": "healthy", "app": "मंडी मित्र v2.0"}

# ── SERVE FRONTEND ─────────────────────────────────────────
@app.get("/")
def serve_app():
    """Serve the Telegram Mini App"""
    index = BASE_DIR / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return {
        "status": "error",
        "message": "index.html not found",
        "looked_in": str(BASE_DIR)
    }

# ── STATIC FILES (CSS/JS agar alag ho toh) ────────────────
# index.html mein sab inline hai, isliye optional hai
static_dir = BASE_DIR / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
