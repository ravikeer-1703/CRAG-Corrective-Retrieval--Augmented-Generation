from SRC.backend.settings import setting
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# creating database base
Base = declarative_base()

# creating an engine
engine = create_engine(setting.DATABASE_URL)

# creating a sesssion
local_session = sessionmaker(bind=engine)


# database dependency function
def get_db():
    session = local_session()
    try:
        yield session
    finally:
        session.close()
