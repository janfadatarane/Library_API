from fastapi import APIRouter
from models import Borrowing, Book, User
from database import SessionLocal
from datetime import datetime

router = APIRouter(
    prefix="/borrowings",
    tags=["Borrowings"]
)
@router.get("/")
def get_borrowings():
    db = SessionLocal()

    borrowings = db.query(Borrowing).all()

    db.close()

    return borrowings
@router.post("/")
def borrow_book(user_id: int, book_id: int):
    db = SessionLocal()

    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        db.close()
        return {"message": "User not found"}

    
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        db.close()
        return {"message": "Book not found"}

    existing_borrowing = db.query(Borrowing).filter(
        Borrowing.user_id == user_id,
        Borrowing.book_id == book_id,
        Borrowing.returned_at.is_(None)
    ).first()
    
    if existing_borrowing:
        db.close()
        return {"message": "You have already borrowed this book"}

    if book.available_copies <= 0:
        db.close()
        return {"message": "No available copies"}

    borrowing = Borrowing(
        user_id=user_id,
        book_id=book_id,
        borrowed_at=datetime.now()
    )

    book.available_copies -= 1

    db.add(borrowing)
    db.commit()
    db.refresh(borrowing)
    db.close()

    return borrowing
@router.post("/return")
def return_book(user_id: int, book_id: int):
    db = SessionLocal()

    borrowing = db.query(Borrowing).filter(
        Borrowing.user_id == user_id,
        Borrowing.book_id == book_id,
        Borrowing.returned_at.is_(None)
    ).first()

    if not borrowing:
        db.close()
        return {"message": "No active borrowing found"}

    book = db.query(Book).filter(Book.id == book_id).first()
    book.available_copies += 1

    borrowing.returned_at = datetime.now()

    db.commit()
    db.close()

    return {"message": "Book returned successfully"}



@router.get("/{user_id}")
def get_user_borrowings(user_id: int):
    db = SessionLocal()

    borrowings = db.query(
        Borrowing,
        Book.title
    ).join(Book, Borrowing.book_id == Book.id
    ).filter(
        Borrowing.user_id == user_id,
        Borrowing.returned_at.is_(None)  
    ).all()

    db.close()

    result = []
    for borrowing, title in borrowings:
        result.append({
            "id": borrowing.id,
            "book_title": title,
            "borrowed_at": borrowing.borrowed_at
        })

    return result
@router.get("/{book_id}")
def get_book_borrowings(book_id: int):
    db = SessionLocal()

    borrowings = db.query(
        Borrowing,
        User.username
    ).join(User, Borrowing.user_id == User.id
    ).filter(
        Borrowing.book_id == book_id,
        Borrowing.returned_at.is_(None)    
    ).all()

    db.close()

    result = []
    for borrowing, username in borrowings:
        result.append({
            "id": borrowing.id,
            "username": username,
            "borrowed_at": borrowing.borrowed_at
        })

    return result
@router.get("/active")
def get_active_borrowings():
    db = SessionLocal()

    borrowings = db.query(
        Borrowing,
        User.username,
        Book.title
    ).join(User, Borrowing.user_id == User.id
    ).join(Book, Borrowing.book_id == Book.id
    ).filter(Borrowing.returned_at.is_(None)
    ).all()

    db.close()

    result = []
    for borrowing, username, title in borrowings:
        result.append({
            "id": borrowing.id,
            "username": username,
            "book_title": title,
            "borrowed_at": borrowing.borrowed_at
        })

    return result