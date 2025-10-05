from fastapi import FastAPI, HTTPException, Query, Response
from repository import Banco
from pydantic import BaseModel
from uuid import uuid1
import json
import os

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

class UserUpdateDTO(BaseModel):
  login: str | None = None
  password: str | None = None
  confirm_password: str|None = None
  role: int | None = None
  
  def to_entity(self):
    return {
      **({"login": self.login} if self.login else {}),
      **({"password": self.password} if self.password else {}),
      **({"role": self.role} if self.password else {})
    }

# ROTAS PARA CRIAÇÂO de usuários
  
@app.get("/users")
def list_users():
  return db_user.select()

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
  if(not(user)):
    raise HTTPException(400, detail={"error": "login ou password inválidos"})
  elif(user["login"] == dto.login or user["password"] == dto.password):
    return {"msg": "usuários conectado com sucesso!"}
  else:
    raise HTTPException(400, detail={"error": "login ou password inválidos"})
    
@app.delete("/auth/user")
def delete_user(id: int =Query(None)):
  if id:
    if(db_user.find_id(id)):
      db_user.delete(id)
      return Response(status_code=204)
  raise HTTPException(400, detail={"error": "usuário não encontrado"})

@app.patch("/auth/user")
def update(dto: UserUpdateDTO, id: int = Query(None)):
  if(not db_user.find_id(id)):
    raise HTTPException(400, detail={"error": "usuário não encontrado"})
  if(dto.password != dto.confirm_password):
    raise HTTPException(status_code=422, detail={"error": "password e comfirm_password não são compatíveis"})
  return db_user.update(id, dto.to_entity())

# ROTA PARA CONVERSAR COM OUTRO USUÁRIO
db_chats = Banco("chats")

class InitChat(BaseModel):
  id_remetente: int 
  id_destinatario: int

class SendMessage(BaseModel):
  message: str
  id_remetente: int

@app.post("/chat")
def create_chat(init_chat: InitChat):
  if(init_chat.id_destinatario == init_chat.id_remetente):
    raise HTTPException(status_code=400, detail={"error": "Remetente e destinatário iguais"})
  if((not db_user.find_id(init_chat.id_remetente) or (not db_user.find_id(init_chat.id_destinatario)))):
    raise HTTPException(400, detail={"error": "remetente ou destinatário não encontrados"})
  if(not db_chats.select(lambda el: 
    ((el["id_remetente"]==init_chat.id_remetente) and (el["id_destinatario"]==init_chat.id_destinatario)) 
    or
    ((el["id_remetente"]==init_chat.id_destinatario) and (el["id_destinatario"]==init_chat.id_remetente)) 
  )):
    id_chat = uuid1().hex 
    db_chats.insert({
      "id_remetente": init_chat.id_remetente, 
      "id_destinatario": init_chat.id_destinatario,
      "id_chat": id_chat
    })
    with open(f"db/{id_chat}.json", "w") as obj:
      obj.write(json.dumps([]))
    return id_chat
  raise HTTPException(400, detail={"error": "remetente e destinatário já tem uma conversa"})

