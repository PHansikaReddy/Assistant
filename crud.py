from models import User, Document

def create_user(db, username, password):
    user = User(username=username, password=password)
    db.add(user)
    db.commit()
    return user

def create_document(db, title, content, user_id):
    doc = Document(title=title, content=content, owner_id=user_id)
    db.add(doc)
    db.commit()
    return doc
