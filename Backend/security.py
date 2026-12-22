import jwt
import os
from dotenv import load_dotenv
from datetime import datetime , timedelta , timezone
from pwdlib import PasswordHash

load_dotenv()

SECRET_KEY  = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15 

def create_access_token(data : dict):

    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta( minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})

    token = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token

def verify_access_token(token : str):

    try:
        playload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        return playload

    except jwt.InvalidTokenError:
        return None

    

password_hash = PasswordHash.recommended()

def hash_password(password : str):
    return password_hash.hash(password)

def verify_password(plain_password:str,hashed_password:str):
    return password_hash.verify(plain_password,hashed_password)

