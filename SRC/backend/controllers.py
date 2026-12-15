from SRC.backend.users_schema import RegistrationSchema, LoginSchema
from sqlalchemy.orm import Session
from SRC.backend.users_data_model import UserModel
from fastapi import HTTPException, status
from SRC.backend.settings import setting

import jwt
from pwdlib import PasswordHash


# ============================= Users Registration ================================================
password_hash = PasswordHash.recommended()
def get_hash_password(password):
    return password_hash.hash(password)

def user_registration(body:RegistrationSchema, db:Session):
    is_user = db.query(UserModel).filter(UserModel.user_name == body.user_name).first()
    if is_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "user already exist...")

    is_email = db.query(UserModel).filter(UserModel.email_id == body.email_id).first()
    if is_email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "email id already exist...")

    hash_password = get_hash_password(body.password)

    new_user = UserModel(
        full_name = body.full_name,
        email_id = body.email_id,
        user_name = body.user_name,
        hash_password = hash_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user



# ============================= user Login controller =============================
def get_verify_password(plain_password, hash_password);
    return password_hash.verify(plain_password, hash_password)

from datetime import datetime, timedelta

def users_login(body: LoginSchema, db:Session):
    is_email = db.query(UserModel).filter(UserModel.email_id == body.email_id).first()
    if not is_email:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail = "Email ID is not registered")

    match_password = get_hash_password(body.password, UserModel.hash_password)

    if not match_password:
        if not is_email:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail = "You have entered incorrect password")
        
    EXPIRE_TIME = datetime.now() + timedelta(minutes=setting.TOKEN_EXPIRE_TIME)

