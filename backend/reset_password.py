from app.database.connection import SessionLocal
from app.models.user import User
from app.security.password import hash_password

db = SessionLocal()

try:
    user = db.query(User).filter(
        User.email == "anjali@example.com"
    ).first()

    if not user:
        print("User not found!")
    else:
        new_password = input("Enter your new password: ")

        if len(new_password) < 8 or len(new_password) > 72:
            print("Password must contain 8-72 characters.")
        else:
            user.password_hash = hash_password(new_password)
            db.commit()

            print("Password reset successful!")

finally:
    db.close()