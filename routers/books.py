from fastapi import APIRouter,Depends
from auth import get_current_admin
from database import SessionLocal
from models import Borrowing
from models import Book
from schemas import BookCreate
router = APIRouter(
    prefix="/books",
    tags=["Books"]
)
@router.get("")
def get_books():
    db = SessionLocal()

    books = db.query(Book).all()

    db.close()
    return books
@router.get("/search")

def search_books(title: str):
        db = SessionLocal()
    
        books = db.query(Book).filter(Book.title.ilike(f"%{title}%")).all()
    
        db.close()
    
        return books
@router.get("/{book_id}")
def get_book(book_id: int):
    db = SessionLocal()

    book = db.query(Book).filter(Book.id == book_id).first()

    db.close()

    if not book:
        return {"message": "Book not found"}

    return book
@router.post("")
def create_book(
    book: BookCreate,
    current_admin = Depends(get_current_admin)
):
    db = SessionLocal()

    new_book = Book(
        title=book.title,
        author=book.author,
        total_copies=book.total_copies,
        available_copies=book.total_copies
    )

    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    db.close()

    return new_book
@router.put("/{book_id}")
def update_book(
    book_id: int,
    title: str,
    author: str,
    total_copies: int,
    current_admin = Depends(get_current_admin)
):
    db = SessionLocal()

    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        db.close()
        return {"message": "Book not found"}

    book.title = title
    book.author = author
    book.total_copies = total_copies
    if book.available_copies > total_copies:
        book.available_copies = total_copies

    db.commit()
    db.refresh(book)
    db.close()

    return book
@router.delete("/{book_id}")
def delete_book(
    book_id: int,
    current_admin = Depends(get_current_admin)
):
    db = SessionLocal()

    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        db.close()
        return {"message": "Book not found"}

    active_borrowings = db.query(Borrowing).filter(
        Borrowing.book_id == book_id,
        Borrowing.returned_at.is_(None)
    ).first()

    if active_borrowings:
        db.close()
        return {"message": "Cannot delete book with active borrowings"}

    db.delete(book)
    db.commit()
    db.close()

    return {"message": "Book deleted successfully"}

