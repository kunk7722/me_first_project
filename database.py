from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# 使用 SQLite 数据库，文件名为 campus.db
SQLALCHEMY_DATABASE_URL = "sqlite:///./campus.db"

# connect_args 只在 SQLite 需要
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()