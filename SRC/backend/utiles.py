from pwdlib import PasswordHash
from fastapi import Request, Header, Depends, status, HTTPException
from SRC.backend.users_data_model import UserModel
from sqlalchemy.orm import Session
from SRC.backend.db import get_db
from SRC.backend.settings import setting
import jwt
from jwt.exceptions import InvalidTokenError


# plain password to hash_password function
password_hash:str = PasswordHash.recommended()
def get_hash_password(password):
    return password_hash.hash(password)

# plain password and hash_password verify function
def get_verify_password(plain_password, hash_password):
    return password_hash.verify(plain_password, hash_password)



# ======================= Dependency Controller ======================================

def is_authorised_user(request: Request, db:Session=Depends(get_db), header:str=Header(...)):
    try:
        token = request.headers.get("header")
        if token is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail = "You are not Authorised")

        payload = jwt.decode(token, setting.SECRET_KEY,  algorithms=[setting.ALGORITHM])
        user_name = payload.get("sub")

        user = db.query(UserModel).filter(UserModel.user_name == user_name).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "user not found")

    except InvalidTokenError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You are not authorised")

    user = db.query(UserModel).filter(UserModel.user_name == user_name).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail = "You are not authorised to access it")

    return user_name
