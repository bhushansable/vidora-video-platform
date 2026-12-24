
from security import hash_password,verify_password
from model import User , Video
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
        db.close()


def delete_user(user_id ,email , password):

    db = sessionlocal()

    try:
        user = db.query(User).filter(
            User.id == user_id
        ).first()

        if user is None:
            return None

        if user.email != email:
            return None
        if not verify_password(password , user.password):
            return None

        db.delete(user)
        db.commit()

        return True

    finally:
        db.close()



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



def create_video(title , description , file_path , thumbnail_path , user_id):

    db = sessionlocal()

    try:
        new_video = Video(
            title = title,
            description = description,
            file_path = file_path,
            thumbnail_path = thumbnail_path,
            user_id = user_id
        )

        db.add(new_video)
        db.commit()
        db.refresh(new_video)

        return new_video

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()






