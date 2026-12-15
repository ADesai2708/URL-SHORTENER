from datetime import datetime, timezone

from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.link import Link

from app.security.dependencies import get_current_user
from app.api.routes import auth, links

from app.database.connection import get_db
from app.database.redis import redis_client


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


app.include_router(links.router)


@app.get("/{code}")
def redirect_url(
    code: str,
    db: Session = Depends(get_db)
):

    # STEP 1: Check Redis cache
    try:
        cached_url = redis_client.get(code)
    except Exception:
        cached_url = None

    # STEP 2: If cache hit, redirect immediately
    if cached_url:
        return RedirectResponse(
            url=cached_url,
            status_code=302
        )

    # STEP 3: Cache miss - query MySQL
    link = db.query(Link).filter(
        Link.code == code,
        Link.is_active == True
    ).first()

    # STEP 4: Check whether link exists
    if not link:
        raise HTTPException(
            status_code=404,
            detail="Short URL not found"
        )

    # STEP 5: Check expiration
    if link.expires_at is not None:

        expiry = link.expires_at.replace(tzinfo=timezone.utc)

        if expiry <= datetime.now(timezone.utc):
            raise HTTPException(
                status_code=410,
                detail="Short URL has expired"
            )

    # STEP 6: Store original URL in Redis
    try:
        redis_client.setex(
            code,
            3600,
            link.long_url
        )
    except Exception:
        pass

    # STEP 7: Redirect
    return RedirectResponse(
        url=link.long_url,
        status_code=302
    )