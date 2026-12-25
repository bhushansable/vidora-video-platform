from fastapi import FastAPI , HTTPException , status , Depends , File , Form , UploadFile
import os
import uuid
from fastapi.security import HTTPBearer , HTTPAuthorizationCredentials
from curd import register_user , login_user ,delete_user,create_video,get_all_videos,get_user_videos , delete_video , update_user_video
from schemas import Register_User,Login_user , Updatevideo
from model import User
from database_connection import sessionlocal
from security import create_access_token , verify_access_token
from storage import upload_file  , delete_file

VIDEO_DIR = "upload/videos"
THUMBNAILS_DIR = "upload/thumbnails"

os.makedirs(VIDEO_DIR,exist_ok=True)
os.makedirs(THUMBNAILS_DIR,exist_ok=True)


security = HTTPBearer()

def get_curent_user(credentials : HTTPAuthorizationCredentials = Depends(security)):

    token = credentials.credentials

    playload = verify_access_token(token)

    if playload is None:
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail="invaild or expired token",
            headers={"WWW-Authenticate":"Bearer"}
        )

    user_id = playload.get("sub")

    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invaild token"
        )

    db = sessionlocal()

    try:
        user = db.query(User).filter(
            User.id == int(user_id)
        ).first()

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="user not found"
            )

        return user

    finally:
        db.close()



def admin_only(current_user : User = Depends(get_curent_user)):

    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This not a admin"
        )

    return current_user


        
        
app = FastAPI(title="Vidora API")

@app.get("/")
def home():
    return {"message":"Vidora API working"}

@app.post("/register",status_code = status.HTTP_201_CREATED)
def user_register(data : Register_User):

    try:
        new_user  = register_user(
        username = data.username,
        email= data.email,
        password= data.password
        )
        
        return{
        "message":"new user created",
        "user":{
        "id":new_user.id,
        "username":new_user.username,
        "email":new_user.email
        }
        }

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Registerion failed . Email may already exits"
        )
  

@app.post("/login")
def login(data : Login_user):
    user = login_user(
        email=data.email,
        password=data.password
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Login failed . Email or password are invailde"
        )

    access_token = create_access_token(
        {
            "sub":str(user.id)
        }
    )

    return {
        "message" : "login Successfull",
        "access_token" : access_token,
        "token_type":"bearer"
    }

@app.delete("/delete")
def delete(data : Login_user , current_user : User = Depends(get_curent_user)):

    deleted = delete_user(
        user_id=current_user.id,
        email=data.email,
        password=data.password
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invaild email or password"
        )

    return{
        "message" : "user delete successfuly",
    }

@app.get("/admin/dashborad")
def admin( current_user : User = Depends(admin_only)):

    return{
        "message":"Welecome admin",
        "username": current_user
    }


@app.post("/videos/upload")
def upload_video(
    title  :str = Form(...),
    description : str = Form(None),
    video_file : UploadFile = File(...),
    thumbnails_file : UploadFile = File(...),
    curent_user : User = Depends(get_curent_user)
    ):

    video_extension = os.path.splitext(video_file.filename or "")[1].lower()

    allowed_video_extensions = {".mp4", ".mov", ".avi", ".mkv"}

    thumbnail_extension = os.path.splitext(thumbnails_file.filename or "")[1].lower()

    allowed_image_extensions = {".png", ".jpg", ".jpeg", ".webp"}

    if video_extension not in allowed_video_extensions:
        raise HTTPException(
            status_code=400,
            detail="Inviled video formate"
        )

    if thumbnail_extension not in allowed_image_extensions:
        raise HTTPException(
            status_code=400,
            detail="Invailde image formate"
        )

    video_key = f"videos/{uuid.uuid4()}{video_extension}"

    thumbnail_key = f"videos/{uuid.uuid4()}{thumbnail_extension}"

    video_uploaded = False
    thumbnail_uploaded = False

    try:
        upload_file(
            file=video_file.file,
            object_key=video_key,
            content_type=video_file.content_type
        )

        video_uploaded = True

        upload_file(
            file=thumbnails_file.file,
            object_key=thumbnail_key,
            content_type=thumbnails_file.content_type
        )

        thumbnail_uploaded = True

        new_video = create_video(
            title=title,
            description=description,
            storage_key=video_key,
            thumbnail_key=thumbnail_key,
            user_id=curent_user.id
        )

        return{
            "message": "Video uploaded successfully",
            "video_id": new_video.id,
            "video_title": new_video.title,
            "storage_key": new_video.storage_key,
            "thumbnail_key": new_video.thumbnail_key
        }
    
    except Exception:
        if video_uploaded :
            delete_file(video_key)

        if thumbnail_uploaded:
            delete_file(video_key)

        raise HTTPException(
            status_code=500,
            detail="file uploade fail"
        )

    finally:
        video_file.file.close()
        thumbnails_file.file.close()



@app.get("/videos")
def videos():
    return get_all_videos()

@app.get("/videos/my")
def my_videos(current_user : User = Depends(get_curent_user)):
    return get_user_videos(current_user.id)

@app.delete("/videos/{video_id}")
def videos(video_id : int , current_user : User = Depends(get_curent_user)):

    result = delete_video(
        video_id=video_id,
        user_id=current_user.id,
        user_role=current_user.role
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Video not found"
        )

    if result is False:
        raise HTTPException(
            status_code=403,
            detail="Your not allowed to delete this video"
           )

    if result["file_path"] and os.path.exists(result["file_path"]):
        os.remove(result["file_path"])

    if result["thumbnail_path"] and os.path.exists(result["thumbnail_path"]):
            os.remove(result["thumbnail_path"])

    return{
        "message":"video deleted sucessfully"
    }



@app.patch("videos/{video_id}")
def update_video_(video_id : int ,data : Updatevideo , cureent_user : User = Depends(get_curent_user)):

    if data.title is None :
        raise HTTPException(
            status_code=400,
            detail="provide title"
        )

    if data.description is None:
        raise HTTPException(
            status_code=400,
            detail="provide description"
        )

    

    updated_video = update_user_video(
        video_id=video_id,
        title=data.title,
        description=data.description,
        user_id=cureent_user.id
    )

    
    if updated_video is None:
        raise HTTPException(
            status_code=404,
            detail="Video not found or you don't own this video"
        )

    return {
        "message": "Video updated successfully",
        "video_id": updated_video.id,
        "title": updated_video.title,
        "description": updated_video.description
    }





        

    







