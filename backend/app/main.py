from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database.connection import get_db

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

@app.get("/db-test")
def database_test(db: Session = Depends(get_db)):
    try:
        print("STEP 1: Database dependency called")

        result = db.execute(text("SELECT 1"))

        print("STEP 2: Query executed successfully")

        return {
            "database": "connected",
            "result": result.scalar()
        }

    except Exception as e:
        print("DATABASE ERROR:", repr(e))

        return {
            "status": "failed",
            "error": str(e),
            "error_type": type(e).__name__
        }