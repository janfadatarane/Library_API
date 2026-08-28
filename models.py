from sqlalchemy import Column, Integer, String, Boolean, DateTime,Date
from database import Base
from datetime import datetime,date
join_date = Column(Date, default=datetime.now)  
class Book(Base):
    __tablename__ = "book"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    author = Column(String)
    total_copies = Column(Integer)
    available_copies = Column(Integer)
class User(Base):
    __tablename__ = "User"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)  
    role = Column(String(20), default="user")            
    join_date = Column(Date, default=date.today)



class Borrowing(Base):
    __tablename__ = "borrowing"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    book_id = Column(Integer)
    borrowed_at = Column(DateTime)
    returned_at = Column(DateTime, nullable=True)