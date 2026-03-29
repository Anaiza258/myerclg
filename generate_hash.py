from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

password = "password123"
hashed = pwd_context.hash(password)

print("=" * 60)
print("PASSWORD HASH GENERATOR")
print("=" * 60)
print(f"Original Password: {password}")
print(f"\nGenerated Hash:")
print(hashed)
print("\n" + "=" * 60)
print("Copy ye hash aur Supabase mein paste kar!")
print("=" * 60)