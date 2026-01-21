from database import SessionLocal
from auth import create_user
from models import User

def create_admin():
    db = SessionLocal()

    # check if admin already exists
    existing_admin = db.query(User).filter(User.username == "PHANSIKA").first()
    if existing_admin:
        print("Admin already exists")
        return

    # create admin
    create_user(db, "PHANSIKA", "PHANSIKA123")
    print("Admin created successfully")

if __name__ == "__main__":
    create_admin()
