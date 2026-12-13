"""Create the first administrator account from the command line.

Run from backend/: python -m app.create_admin
"""
from getpass import getpass
from sqlalchemy import select
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.domain import User

def main():
    email = input("Administrator email: ").strip().lower()
    full_name = input("Administrator name: ").strip()
    password = getpass("Password (8+ characters): ")
    if len(password) < 8:
        raise SystemExit("Password must contain at least 8 characters.")
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == email))
        if user:
            user.role = "admin"
            user.password_hash = hash_password(password)
            user.full_name = full_name
        else:
            db.add(User(email=email, full_name=full_name, password_hash=hash_password(password), role="admin"))
        db.commit()
    print("Administrator account is ready. Keep these credentials private.")

if __name__ == "__main__":
    main()
