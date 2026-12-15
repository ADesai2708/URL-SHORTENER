from app.security.password import hash_password, verify_password

password = "mypassword123"

# Generate hash
hashed_password = hash_password(password)

print("Original password:", password)
print("Hashed password:", hashed_password)

# Verify correct password
print("\nCorrect password:", verify_password(password, hashed_password))

# Verify incorrect password
print("Incorrect password:", verify_password("wrongpassword", hashed_password))