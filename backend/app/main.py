from fastapi import FastAPI
from fastapi import Depends
from app.models.user import User
from app.security.dependencies import get_current_user
from app.api.routes import auth, links
app = FastAPI(
    title="URL Shortener API",
    description="A scalable URL shortening service",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to URL Shortener API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


app.include_router(auth.router)
@app.get("/api/auth/me")
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "email": current_user.email,
        "created_at": current_user.created_at
    }