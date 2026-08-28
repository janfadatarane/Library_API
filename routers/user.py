from fastapi import APIRouter
from models import User
from database import SessionLocal
from models import Borrowing
from datetime import datetime
from datetime import date
from auth import hash_password 
router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.get("/")
def get_users():
    db = SessionLocal()

    users = db.query(User).all()

    db.close()

    return users
@router.post("/")
def create_user(username: str, email: str):
    db = SessionLocal()

    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        db.close()
        return {"message": "Email already exists"}

    new_user = User(
        username=username,
        email=email,
        join_date=datetime.now()
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    db.close()

    return new_user
 
@router.get("/{user_id}")
def get_user(user_id: int):
    db = SessionLocal()

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        db.close()
        return {"message": "User not found"}

    db.close()
    return user
@router.get("/search")
def search_users(username: str = None, email: str = None):
    db = SessionLocal()

    query = db.query(User)

    if username:
        query = query.filter(User.username.ilike(f"%{username}%"))
    if email:
        query = query.filter(User.email.ilike(f"%{email}%"))

    users = query.all()
    db.close()
    return users
@router.put("/{user_id}")
def update_user(user_id: int, username: str, email: str):
    db = SessionLocal()

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        db.close()
        return {"message": "User not found"}

    existing_user = db.query(User).filter(User.email == email, User.id != user_id).first()
    if existing_user:
        db.close()
        return {"message": "Email already exists"}

    user.username = username
    user.email = email

    db.commit()
    db.refresh(user)
    db.close()

    return user
@router.delete("/{user_id}")
def delete_user(user_id: int):
    db = SessionLocal()

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        db.close()
        return {"message": "User not found"}

    active_borrowings = db.query(Borrowing).filter(
        Borrowing.user_id == user_id,
        Borrowing.returned_at.is_(None)
    ).first()

    if active_borrowings:
        db.close()
        return {"message": "Cannot delete user with active borrowings"}

    db.delete(user)
    db.commit()
    db.close()

    return {"message": "User deleted successfully"}
@router.post("/register")
def register_user(username: str, email: str, password: str):
    db = SessionLocal()

    existing = db.query(User).filter(User.email == email).first()
    if existing:
        db.close()
        return {"message": "Email already exists"}

    hashed = hash_password(password)

    new_user = User(
        username=username,
        email=email,
        password_hash=hashed,
        role="user",
        join_date=date.today()
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    db.close()

    return {"message": "User created successfully", "user_id": new_user.id}

