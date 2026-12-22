from security import hash_password,verify_password
from model import User
from database_connection import sessionlocal

def register_user(username,email,password):

    db = sessionlocal()

    try:
        hashed_password = hash_password(password)
        new_user = User(
            username = username,
            email = email,
            password = hashed_password
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return new_user

    except Exception:
        db.rollback()
        raise

    finally:
        db.close


def login_user(email,password):

    db = sessionlocal()

    try:
        user = db.query(User).filter(
            User.email == email
        ).first()

        if user is None:
            return None

        if not verify_password(password,user.password):
            return None

        return user

    finally:
        db.close()

