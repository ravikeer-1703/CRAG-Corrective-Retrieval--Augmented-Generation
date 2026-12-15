from SRC.backend.db import Base
from sqlalchemy import Column, String, Integer


class UserModel(Base):
    __tablename__ = "user_credentials"

    user_id = Column(Integer, primary_key=True)
    full_name = Column(String(100), nullable=False)
    email_id = Column(String(200), nullable=False, unique=True)
    user_name = Column(String(100), nullable=False, unique=True)
    hash_password = Column(String(256), nullable=False)
