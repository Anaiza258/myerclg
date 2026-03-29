from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import ENVIRONMENT
from app.database import supabase
from app.routes import auth, events  # ← EVENTS ROUTER ADD KARO

# FastAPI app initialize karo
app = FastAPI(
    title="Myers College API",
    description="Events Management System",
    version="1.0.0"
)

# ✅ SAFE CORS
if ENVIRONMENT == "development":
    allow_origins = ["*"]
else:
    allow_origins = [
        "https://yourdomain.com",
        "https://www.yourdomain.com",
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ← ROUTERS INCLUDE KARO
app.include_router(auth.router)
app.include_router(events.router)  # ← EVENTS ROUTER

@app.get("/")
def root():
    return {
        "message": "✅ Myers College API is running!",
        "environment": ENVIRONMENT,
        "docs": "Visit /docs for API documentation"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}