from sqlalchemy import Integer, String, Column, SmallInteger
from database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    login = Column(String(255), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    name = Column(String(255))
    role = Column(SmallInteger, default=1, nullable=False)