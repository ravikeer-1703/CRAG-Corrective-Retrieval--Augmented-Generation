from SRC.backend.db import Base
from sqlalchemy import Column, String, Integer, Text, DateTime, ForeignKey
from sqlalchemy.sql import func



class UserModel(Base):
    __tablename__ = "user_credentials"

    user_id = Column(Integer, primary_key=True)
    full_name = Column(String(100), nullable=False)
    email_id = Column(String(200), nullable=False, unique=True)
    user_name = Column(String(100), nullable=False, unique=True)
    hash_password = Column(String(256), nullable=False)


class ChatModel(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_name = Column(String(100), ForeignKey("user_credentials.user_name"),nullable=False)
    conversation_id = Column(String(100), nullable=False, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)