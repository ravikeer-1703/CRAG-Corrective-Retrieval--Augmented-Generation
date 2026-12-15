from SRC.backend.users_schema import RegistrationSchema
from sqlalchemy.orm import Session
from SRC.backend.users_data_model import UserModel
from fastapi import HTTPException

import jwt
from pwdlib import PasswordHash


# ============================= Users Registration ================================================
password_hash = PasswordHash.recommended()
def get_hash_password(password):
    return password_hash.hash(password)

def user_registration(body:RegistrationSchema, db:Session):
    is_user = db.query(UserModel).filter(UserModel.user_name == body.user_name).first()
    if is_user:
        raise HTTPException(400, detail = "user already exist...")

    is_email = db.query(UserModel).filter(UserModel.email_id == body.email_id).first()
    if is_email:
        raise HTTPException(400, detail = "email id already exist...")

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
