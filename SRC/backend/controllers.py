from SRC.backend.users_schema import RegistrationSchema, LoginSchema, ChatSchema
from sqlalchemy.orm import Session
from sqlalchemy import text
from SRC.backend.users_data_model import UserModel, ChatModel
from fastapi import HTTPException, status, Header, Request, Depends
from SRC.backend.settings import setting
from datetime import datetime, timedelta, timezone
from SRC.backend.utiles import get_hash_password, get_verify_password
from SRC.RAG.main import workflow_object
from uuid import uuid4
from jwt.exceptions import InvalidTokenError
from SRC.backend.db import get_db
from langchain_core.messages import HumanMessage
from SRC.RAG.models import state
from fastapi.responses import StreamingResponse


import jwt

# ========================= Health Check controller ================================
def health_check(db: Session):
    health_status = {"api": "healthy", "database": "unknown", "overall_status": "healthy"}
    try:
        db.execute(text("SELECT 1"))
        health_status["database"] = "healthy"

    except Exception:
        health_status["database"] = "unhealthy"
        health_status["overall_status"] = "unhealthy"
        raise HTTPException(status_code=503, detail=health_status)
    
    return health_status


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
        return {"access_token": token}
    
    except Exception as e:
        return {"error": e}



# ========================== LLM Model chat controller ======================    
def chat_function(body: ChatSchema, db:Session, current_user:str):
    # Create a new conversation ID if needed
    conversation_id = (body.conversation_id if body.conversation_id else str(uuid4()))
    config = {"configurable": {"thread_id": conversation_id}}

    # Run the CRAG graph with conversation memory
    model_response = workflow_object.invoke(
        {
            "question": body.question,
            "docs": [],
            "answer": "",
            "messages": [HumanMessage(content=body.question)]
        },
        config=config)

    answer = model_response["answer"]

    if isinstance(answer, list):
        answer_text = answer[0]["text"]
    elif isinstance(answer, str):
        answer_text = answer
    else:
        answer_text = str(answer)

    # Save conversation message in MySQL
    new_chat = ChatModel(
        conversation_id=conversation_id,
        user_name = current_user,
        question=body.question,
        answer=answer_text
    )

    db.add(new_chat)
    db.commit()
    db.refresh(new_chat)

    # Return Response
    return {
        "conversation_id": conversation_id,
        "chat": answer
        }


# ========================== Previous chat history controller ======================
def chat_history(db: Session, current_user: str):
    chats = (
        db.query(ChatModel)
        .filter(ChatModel.user_name == current_user)
        .order_by(ChatModel.created_at.asc(), ChatModel.id.asc())
        .all()
    )

    conversations = {}
    for chat in chats:
        conversation = conversations.setdefault(
            chat.conversation_id,
            {
                "conversation_id": chat.conversation_id,
                "title": chat.question,
                "messages": [],
                "created_at": chat.created_at.isoformat() if chat.created_at else None,
            },
        )
        conversation["messages"].append({
            "role": "user",
            "content": chat.question,
        })
        conversation["messages"].append({
            "role": "assistant",
            "content": chat.answer,
        })

    return {
        "conversations": list(reversed(list(conversations.values())))
    }