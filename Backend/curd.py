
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



def create_video(title , description , storage_key, thumbnail_key , user_id):

    db = sessionlocal()

    try:
        new_video = Video(
            title = title,
            description = description,
            storage_key = storage_key,
            thumbnail_key = thumbnail_key,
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


def get_all_videos():

    db = sessionlocal()

    try:
        videos = db.query(Video).order_by(
            Video.created_at.desc()
        ).all()

        return videos

    finally:
        db.close()


def get_user_videos(user_id):

    db = sessionlocal()

    try:

        videos = db.query(Video).filter(
            Video.user_id == user_id
        ).order_by(Video.created_at.desc()).all()

        return videos

    finally:
        db.close()


def delete_video(video_id , user_id , user_role):

    db = sessionlocal()

    try:
        video = db.query(Video).filter(
            Video.id == video_id
        ).first()

        if video is None:
            return None

        if video.user_id != user_id and user_role != "admin":
            return False

        filePath = video.storage_key
        thumbnailpath = video.thumbnail_key

        db.delete(video)
        db.commit()

        return {
            "filePath" : filePath,
            "thumbnailpath" : thumbnailpath
            }

    except Exception:
        db.rollback()
        raise


    finally:
        db.close()


def update_user_video(video_id , user_id , title , description):

    db = sessionlocal()

    try:
        video = db.query(Video).filter(
            Video.id == video_id,
            Video.user_id == user_id
        ).first()

        if video is None:
            return None

        if title is not None:
            video.title = title

        if description is not None:
            video.description = description

        db.commit()
        db.refresh(video)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()




    





