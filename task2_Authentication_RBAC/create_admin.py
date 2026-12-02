from getpass import getpass

from database import Base, engine, SessionLocal
from models import User
from auth import hash_password

Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    username = input("Enter admin username: ").strip()
    email = input("Enter admin email: ").strip()
    password = getpass("Enter admin password: ")

    if len(username) < 3:
        raise ValueError("Username must contain at least 3 characters.")

    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    existing = db.query(User).filter(
        (User.username == username) | (User.email == email)
    ).first()

    if existing:
        raise ValueError("Username or email already exists.")

    admin = User(
        username=username,
        email=email,
        hashed_password=hash_password(password),
        role="admin",
        is_active=True
    )

    db.add(admin)
    db.commit()

    print("Admin account created successfully!")

except Exception as error:
    db.rollback()
    print("Error:", error)

finally:
    db.close()