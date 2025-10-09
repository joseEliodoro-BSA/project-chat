from sqlalchemy import Column, String, Integer, Text
from database import Base

class Chat:
    __tablename__ = "chats"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255))
    describe = Column(Text)