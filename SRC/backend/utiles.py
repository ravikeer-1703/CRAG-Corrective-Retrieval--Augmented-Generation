from pwdlib import PasswordHash
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from SRC.backend.users_data_model import UserModel
from fastapi import HTTPException, status, Depends
from jwt.exceptions import InvalidTokenError
from SRC.backend.db import get_db
import jwt
from SRC.backend.settings import setting


# plain password to hash_password function
password_hash:str = PasswordHash.recommended()
def get_hash_password(password):
    return password_hash.hash(password)

# plain password and hash_password verify function
def get_verify_password(plain_password, hash_password):
    return password_hash.verify(plain_password, hash_password)


# ======================= User Authentication Controller ======================================
security = HTTPBearer(auto_error=False)
def is_auth(credentials:HTTPAuthorizationCredentials = Depends(security), db:Session = Depends(get_db)):
    try:
        if credentials is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail = "You are not Authorised")

        token = credentials.credentials
        payload = jwt.decode(token, setting.SECRET_KEY, setting.ALGORITHM)
        user = payload.get("sub")

        user = db.query(UserModel).filter(UserModel.user_name == user).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "user not found")

    except InvalidTokenError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You are not authorised")

    user = db.query(UserModel).filter(UserModel.user_name == user).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail = "You are not authorised to access it")

    return user