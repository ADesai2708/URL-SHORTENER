from app.database.connection import SessionLocal
from app.models.user import User

db = SessionLocal()

try:
    users = db.query(User).all()

    print("\nRegistered accounts:")

    for user in users:
        print(f"ID: {user.id} | Email: {user.email}")

finally:
    db.close()