from fastapi import FastAPI
from app.api.routes import auth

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