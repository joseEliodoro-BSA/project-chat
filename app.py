from fastapi import FastAPI, HTTPException
from repository import Banco
from pydantic import BaseModel

app = FastAPI()
db_user = Banco("users")
# Comando para rodar o projeto
# uvicorn main:app --reload

class UserDTO(BaseModel):
  login: str 
  password: str
  confirm_password: str
  role: int = 1
  
class LoginDTO(BaseModel):
  login: str 
  password: str


@app.get("/")
def hello():
  return {"nome": "jose carlos"}

def find_by_login(login: str):
  users = db_user.select(lambda el: el["login"]==login)
  if(len(users) == 1):
    return users[0]
  return users

@app.post("/auth/create-user")
def create_user(user_dto: UserDTO):
  if(user_dto.password != user_dto.confirm_password):
    raise HTTPException(status_code=422, detail={"error": "password e comfirm_password não são compatíveis"})
  
  users = find_by_login(user_dto.login)
  if(len(users) > 0):
    raise HTTPException(status_code=400, detail={"error": "login já cadastrado."})
  
  user = db_user.insert({
    "login": user_dto.login,
    "password": user_dto.password,
    "role": user_dto.role
  })
  
  return user

@app.post("/auth/login")
def login(dto: LoginDTO):
  user = find_by_login(dto.login)
  if(len(user) == 0):
    raise HTTPException(400, detail={"error": "login ou password inválidos"})
  elif(user[0]["login"] == dto.login or user[0]["password"] == dto.password):
    return {"msg": "usuários conectado com sucesso!"}
  else:
    raise HTTPException(400, detail={"error": "login ou password inválidos"})
    
