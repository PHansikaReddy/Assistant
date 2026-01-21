from fastapi import FastAPI, Request, Form, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from starlette.middleware.sessions import SessionMiddleware

import os
import shutil
import time

# ---- Database & Auth ----
from database import SessionLocal, engine
from models import Base
from auth import create_user, authenticate_user

# ---- AI & Utils ----
from ai_engine.factory import get_ai_engine
from utils.pdf_extractor import extract_text_from_pdf
from utils.image_extractor import extract_text_from_image

# ----------------------------
# App setup
# ----------------------------
app = FastAPI(title="AI Document Chatbot")

app.add_middleware(
    SessionMiddleware,
    secret_key="super-secret-key-change-this"
)

templates = Jinja2Templates(directory="templates")

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ----------------------------
# Database init
# ----------------------------
Base.metadata.create_all(bind=engine)

# ----------------------------
# In-memory state (demo-safe)
# ----------------------------
chat_history = []
current_uploaded_file = None

# ----------------------------
# Helpers
# ----------------------------
def get_current_user(request: Request):
    return request.session.get("user")

# ----------------------------
# Auth routes
# ----------------------------
@app.get("/signup", response_class=HTMLResponse)
def signup_page(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})



@app.post("/signup")
def signup(username: str = Form(...), password: str = Form(...)):
    db = SessionLocal()
    try:
        create_user(db, username, password)
    finally:
        db.close()

    return RedirectResponse("/login", status_code=303)


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@app.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    db = SessionLocal()
    try:
        user = authenticate_user(db, username, password)
    finally:
        db.close()

    if not user:
        return HTMLResponse("Invalid credentials", status_code=401)

    request.session["user"] = user.username
    return RedirectResponse("/", status_code=303)



@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=303)


# ----------------------------
# Home (Protected)
# ----------------------------

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    user = get_current_user(request)

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "user": user,
            "history": chat_history if user else [],
            "uploaded_file": current_uploaded_file if user else None
        }
    )

# ----------------------------
# Analyze / Chat
# ----------------------------
@app.post("/analyze", response_class=HTMLResponse)
def analyze(
    request: Request,
    query: str = Form(...),
    file: UploadFile = File(None)
):
    if not get_current_user(request):
        return RedirectResponse("/login", status_code=302)

    global chat_history, current_uploaded_file

    extracted_text = ""

    # ----- Handle file upload -----
    if file and file.filename:
        current_uploaded_file = file.filename
        file_path = os.path.join(UPLOAD_DIR, file.filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        if file.filename.lower().endswith(".pdf"):
            extracted_text = extract_text_from_pdf(file_path)

        elif file.filename.lower().endswith((".png", ".jpg", ".jpeg")):
            extracted_text = extract_text_from_image(file_path)

        # Reset chat for new document
        chat_history = [
            {"role": "system", "content": extracted_text}
        ]

    # ----- Add user message -----
    chat_history.append({"role": "user", "content": query})

    # ----- Build conversation -----
    conversation = ""
    for msg in chat_history:
        conversation += f"{msg['role'].upper()}: {msg['content']}\n"

    # ----- Call LLaMA (Ollama) -----
    start = time.time()
    ai = get_ai_engine(use_llm=True)

    answer = ai.respond(
        "Answer the user using the context below:",
        conversation
    )

    response_time = round(time.time() - start, 2)

    chat_history.append({"role": "assistant", "content": answer})

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "history": chat_history,
            "uploaded_file": current_uploaded_file,
            "response_time": response_time
        }
    )

# ----------------------------
# Clear uploaded document
# ----------------------------
@app.post("/clear", response_class=HTMLResponse)
def clear_document(request: Request):
    if not get_current_user(request):
        return RedirectResponse("/login", status_code=302)

    global chat_history, current_uploaded_file

    chat_history = []
    current_uploaded_file = None

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "history": [],
            "uploaded_file": None
        }
    )


from fastapi import Request
from fastapi.responses import HTMLResponse
from database import SessionLocal
from models import User   # ✅ REQUIRED IMPORT

@app.get("/admin/users", response_class=HTMLResponse)
def list_users(request: Request):
    current_user = request.session.get("user")

    if current_user != "PHANSIKA":
        return HTMLResponse("Access denied", status_code=403)

    db = SessionLocal()
    users = db.query(User).all()

    return templates.TemplateResponse(
        "admin_users.html",
        {
            "request": request,
            "users": users
        }
    )
@app.post("/admin/make-admin/{user_id}")
def make_admin(user_id: int, request: Request):
    current_user = request.session.get("user")

    if current_user != "admin":
        return HTMLResponse("Access denied", status_code=403)

    db = SessionLocal()
    user = db.query(User).filter(User.id == user_id).first()

    user.role = "admin"
    db.commit()

    return RedirectResponse("/admin/users", status_code=302)
