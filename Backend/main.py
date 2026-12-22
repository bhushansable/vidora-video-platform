from fastapi import FastAPI , HTTPException , status , Depends
from fastapi.security import HTTPBearer , HTTPAuthorizationCredentials
from curd import register_user , login_user
from schemas import Register_User,Login_user
from security import create_access_token , verify_access_token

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






