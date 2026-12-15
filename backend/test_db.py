from app.database.connection import SessionLocal
from app.models.user import User

# Create database session
db = SessionLocal()

try:
    # Create a new user object
    new_user = User(
        email="anjali@example.com",
        password_hash="dummy_hashed_password"
    )

    # Add user to session
    db.add(new_user)

    # Save changes to MySQL
    db.commit()

    # Refresh object to get generated database values
    db.refresh(new_user)

    print("User created successfully!")
    print("User ID:", new_user.id)
    print("Email:", new_user.email)
    print("Created At:", new_user.created_at)

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()