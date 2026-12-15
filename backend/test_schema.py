from app.schemas.user import UserCreate

# Valid input
user = UserCreate(
    email="anjali@example.com",
    password="mypassword123"
)

print("Email:", user.email)
print("Password:", user.password)

print("\nSchema validation successful!")