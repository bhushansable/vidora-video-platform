
from pydantic import BaseModel , EmailStr

class Register_User(BaseModel):
    username : str
    email : EmailStr
    password : str


class Login_user(BaseModel):
    email : str
    password : str