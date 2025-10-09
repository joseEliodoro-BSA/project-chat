from pydantic import BaseModel
from typing import List

class ChatSchema(BaseModel):
  name: str
  describe: str | None = None

class ChatCreateSchema(ChatSchema):
  list_users: List[int]

class ChatResponseSchema(ChatSchema):
  id: int
  class Config:
    from_attributes = True

class ChatUpdateSchema(BaseModel):
  name: str | None = None
  describe: str | None = None
