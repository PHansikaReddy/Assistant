from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    password: str

class DocumentCreate(BaseModel):
    title: str
    content: str

class QueryRequest(BaseModel):
    query: str
    data: str
