from fastapi import FastAPI
from pydantic import BaseModel
from routers import user, books, borrowing, login 
from database import engine, Base
 

app = FastAPI()
Base.metadata.create_all(bind=engine)


from routers import user, books, borrowing, login
app.include_router(user.router)
app.include_router(books.router)
app.include_router(borrowing.router)
app.include_router(login.router)  












