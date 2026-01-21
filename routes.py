from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from schemas import UserCreate, DocumentCreate, QueryRequest
from crud import create_user, create_document
from auth import create_token
from ai_engine.factory import get_ai_engine

router = APIRouter()

@router.post("/signup")
def signup(user: UserCreate, db: Session = Depends(get_db)):
    create_user(db, user.username, user.password)
    return {"message": "User created"}

@router.post("/login")
def login(user: UserCreate):
    token = create_token(user.username)
    return {"access_token": token}

@router.post("/document")
def upload_document(doc: DocumentCreate, db: Session = Depends(get_db)):
    create_document(db, doc.title, doc.content, user_id=1)
    return {"message": "Document stored"}

@router.post("/query")
def query_ai(req: QueryRequest):
    
    ai = get_ai_engine(use_llm=True)

    response = ai.respond(req.query, req.data)
    return {"response": response}
