from app.database.connection import SessionLocal
from app.models.user import User

db = SessionLocal()

try:
    # 1. Retrieve all users
    users = db.query(User).all()

    print("\nALL USERS:")
    for user in users:
        print(user.id, user.email)

    # 2. Retrieve user by ID
    user = db.query(User).filter(User.id == 1).first()

    print("\nUSER BY ID:")
    print(user.email if user else "User not found")

    # 3. Retrieve user by email
    user = db.query(User).filter(
        User.email == "anjali@example.com"
    ).first()

    print("\nUSER BY EMAIL:")
    print(user.email if user else "User not found")

finally:
    db.close()