from fastapi import FastAPI
from repository import Banco
from pydantic import BaseModel

app = FastAPI()
users = Banco("users")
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

