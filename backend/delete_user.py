from app.database.connection import SessionLocal
from app.models.user import User

db = SessionLocal()

try:
    # Find user by ID
    user = db.query(User).filter(User.id == 1).first()

    if user:
        db.delete(user)
        db.commit()

        print("User deleted successfully!")

    else:
        print("User not found")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()