from datetime import datetime, timezone

from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
import json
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
@app.get("/{code}")
@app.get("/{code}")
def redirect_url(
    code: str,
    db: Session = Depends(get_db)
):
    # STEP 1: Try Redis cache
    try:
        cached_data = redis_client.get(code)

        if cached_data:
            try:
                cache_data = json.loads(cached_data)

                # Check expiration from cached metadata
                expires_at = cache_data.get("expires_at")

                if expires_at:
                    expiry = datetime.fromisoformat(expires_at)

                    if expiry <= datetime.now(timezone.utc):
                        redis_client.delete(code)

                        raise HTTPException(
                            status_code=410,
                            detail="Short URL has expired"
                        )

                return RedirectResponse(
                    url=cache_data["long_url"],
                    status_code=302
                )

            except json.JSONDecodeError:
                # Old cache format: discard and query MySQL
                redis_client.delete(code)

    except HTTPException:
        raise

    except Exception as redis_error:
        print("REDIS READ ERROR:", repr(redis_error))

    # STEP 2: Cache miss - query MySQL
    link = db.query(Link).filter(
        Link.code == code,
        Link.is_active == True
    ).first()

    # STEP 3: Check whether link exists
    if not link:
        raise HTTPException(
            status_code=404,
            detail="Short URL not found"
        )

    # STEP 4: Check expiration
    now = datetime.now(timezone.utc)

    expiry = None

    if link.expires_at is not None:
        expiry = link.expires_at.replace(
            tzinfo=timezone.utc
        )

        remaining_seconds = (
            expiry - now
        ).total_seconds()

        if remaining_seconds <= 0:
            raise HTTPException(
                status_code=410,
                detail="Short URL has expired"
            )

        ttl = min(3600, int(remaining_seconds))

    else:
        ttl = 3600

    # STEP 5: Prepare cache data
    cache_data = {
        "long_url": link.long_url,
        "expires_at": (
            expiry.isoformat() if expiry else None
        )
    }

    # STEP 6: Store in Redis
    try:
        if ttl > 0:
            redis_client.setex(
                code,
                ttl,
                json.dumps(cache_data)
            )

            print("REDIS CACHE UPDATED:", code)

    except Exception as redis_error:
        print("REDIS WRITE ERROR:", repr(redis_error))

    # STEP 7: Redirect
    return RedirectResponse(
        url=link.long_url,
        status_code=302
    )