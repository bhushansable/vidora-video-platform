from fastapi import FastAPI , HTTPException , status
from curd import register_user
from schemas import User

app = FastAPI(title="Vidora API")

@app.get("/")
def home():
    return {"message":"Vidora API working"}

@app.post("/register",status_code = status.HTTP_201_CREATED)
def user_register(data : User):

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
  






