import uuid

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from app.database.redis import redis_client
from app.database.connection import get_db
from app.models.link import Link
from app.models.user import User
from app.schemas.link import LinkCreate, LinkResponse
from app.security.dependencies import get_current_user
from app.core.base62 import encode_base62


router = APIRouter(
    prefix="/api/links",
    tags=["Links"]
)


@router.post(
    "",
    response_model=LinkResponse,
    status_code=status.HTTP_201_CREATED
)
def create_link(
    link_data: LinkCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    try:
        # Step 1: Create a temporary unique code
        temporary_code = "tmp_" + uuid.uuid4().hex

        # Step 2: Create link object
        new_link = Link(
            user_id=current_user.id,
            code=temporary_code,
            long_url=str(link_data.long_url),
            expires_at=link_data.expires_at
        )

        # Step 3: Add object to session
        db.add(new_link)

        # Step 4: Send INSERT to database and retrieve ID
        db.flush()

        # Step 5: Generate Base62 code using database ID
        short_code = encode_base62(new_link.id)

        # Step 6: Replace temporary code
        new_link.code = short_code

        # Step 7: Commit transaction
        db.commit()

        # Step 8: Refresh database object
        db.refresh(new_link)

        # Step 9: Construct short URL
        short_url = str(request.base_url) + short_code

        return LinkResponse(
            id=new_link.id,
            code=new_link.code,
            long_url=new_link.long_url,
            short_url=short_url,
            expires_at=new_link.expires_at,
            created_at=new_link.created_at
        )

    except Exception as e:
        db.rollback()

        print("LINK CREATION ERROR:", repr(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
@router.get("")
def get_my_links(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    links = db.query(Link).filter(
        Link.user_id == current_user.id
    ).all()

    return [
        {
            "id": link.id,
            "code": link.code,
            "long_url": link.long_url,
            "short_url": f"http://127.0.0.1:8000/{link.code}",
            "expires_at": link.expires_at,
            "created_at": link.created_at
        }
        for link in links
    ]
@router.delete("/{code}")
@router.delete("/{code}")
def delete_link(
    code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    link = db.query(Link).filter(
        Link.code == code,
        Link.user_id == current_user.id
    ).first()

    if not link:
        raise HTTPException(
            status_code=404,
            detail="Link not found"
        )

    try:
        # Step 1: Delete link from MySQL
        db.delete(link)
        db.commit()

        # Step 2: Remove corresponding Redis cache
        try:
            redis_client.delete(code)
        except Exception as redis_error:
            print("REDIS CACHE INVALIDATION ERROR:", repr(redis_error))

        return {
            "message": "Link deleted successfully",
            "code": code
        }

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not delete link"
        )