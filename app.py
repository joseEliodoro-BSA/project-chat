from fastapi import FastAPI, HTTPException
from repository import Banco
from pydantic import BaseModel

app = FastAPI()
db_user = Banco("users")
# Comando para rodar o projeto
# uvicorn main:app --reload

class User_DTO(BaseModel):
  login: str 
  password: str
  confirm_password: str
  role: int = 1


@app.get("/")
def hello():
  return {"nome": "jose carlos"}

@app.post("/auth/create-user")
def create_user(user_dto: User_DTO):
  if(user_dto.password != user_dto.confirm_password):
    raise HTTPException(status_code=422, detail={"error": "Password and confirmation do not match."})
  
  user = db_user.insert({
    "login": user_dto.login,
    "password": user_dto.password,
    "role": user_dto.role
  })
  
  return user
