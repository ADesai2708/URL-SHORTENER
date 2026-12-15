from app.database.connection import SessionLocal
from app.models.user import User

db = SessionLocal()

try:
    # Find user
    user = db.query(User).filter(User.id == 1).first()

    if user:
        # Update email
        user.email = "anjali.updated@example.com"

        # Save changes
        db.commit()
        db.refresh(user)

        print("User updated successfully!")
        print("Updated email:", user.email)

    else:
        print("User not found")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()