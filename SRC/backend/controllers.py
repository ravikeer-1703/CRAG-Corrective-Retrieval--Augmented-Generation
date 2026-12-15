from SRC.backend.users_schema import RegistrationSchema, LoginSchema
from sqlalchemy.orm import Session
from SRC.backend.users_data_model import UserModel
from fastapi import HTTPException, status, Depends
from SRC.backend.settings import setting
from datetime import datetime, timedelta, timezone
from SRC.backend.utiles import get_hash_password, get_verify_password

import jwt



# ============================= Users Registration ================================================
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



# =================================== user Login controller ==================================
def users_login(body: LoginSchema, db:Session):
    try:
        user = db.query(UserModel).filter(UserModel.user_name == body.user_name).first()
        
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail = "You have entered incorrect user name")

        if not get_verify_password(body.password, user.hash_password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail = "You have entered incorrect password")
            
        EXPIRE_TIME = datetime.now(timezone.utc) + timedelta(minutes=int(setting.TOKEN_EXPIRE_TIME))
        payload = {"sub": user.user_name, "exp": EXPIRE_TIME}
        token = jwt.encode(payload, setting.SECRET_KEY, setting.ALGORITHM)
        return {"access_token": token, "token_type": "bearer"}
    
    except Exception as e:
        return {"error": e}



    
    