from fastapi import FastAPI, HTTPException, Query, Response, Depends
from repository import Banco
from pydantic import BaseModel
from sqlalchemy.orm import Session
from uuid import uuid1

# Bibliotecas nativas do python
from typing import List
import json
import os

# Import dos schemas do projeto
from schemas.user_schema import UserCreateSchema, LoginSchema, UserResponseSchema, UserUpdateSchema

# Importando models do projeto
from database import Base, sessionLocal, engine
from models.user_model import User


# declaração de variáveis globais

Base.metadata.create_all(bind=engine) # Criando tabela de usuários

app = FastAPI()
db_user = Banco("users")
# Comando para rodar o projeto
# uvicorn main:app --reload

def get_db():
  db = sessionLocal()
  try: 
    yield db
  finally:
    db.close()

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
  
@app.get("/users", response_model=List[UserResponseSchema])
def list_users(db: Session = Depends(get_db)):
  return db.query(User).all()

def find_by_login(login: str, db: Session) -> User:
  user: User = db.query(User).where(User.login == login).first()
  return user

@app.post("/auth/create-user", response_model=UserResponseSchema)
def create_user(user_dto: UserCreateSchema, db: Session = Depends(get_db)):
  if(user_dto.password != user_dto.confirm_password):
    raise HTTPException(status_code=422, detail={"error": "password e comfirm_password não são compatíveis"})
  user = User(**user_dto.model_dump(exclude={"confirm_password"}))
  
  if(find_by_login(user_dto.login, db)):
    raise HTTPException(status_code=400, detail={"error": "login já cadastrado."})
  
  db.add(user)
  db.commit()
  db.refresh(user)
  
  return user

@app.post("/auth/login")
def login(dto: LoginSchema, db: Session = Depends(get_db)):
  # if(not(user)):
  #   raise HTTPException(400, detail={"error": "login ou password inválidos"})
  # elif(user["login"] == dto.login or user["password"] == dto.password):
  #   return {"msg": "usuários conectado com sucesso!"}
  # else:
  #   raise HTTPException(400, detail={"error": "login ou password inválidos"})
  user: User = find_by_login(dto.login, db)
  if((not user) or (user.password != dto.password)):
    raise HTTPException(400, detail={"error": "login ou password inválidos"})
  
  return {"msg": "usuários conectado com sucesso!"}
  
    
def find_user_id(id: int, db: Session):
  user = db.query(User).where(User.id==id).first()
  return user

@app.delete("/auth/user")
def delete_user(id: int =Query(None), db: Session = Depends(get_db)):
  user: User = find_user_id(id, db)
  if(not user):
    raise HTTPException(400, detail={"error": "usuário não encontrado"})
  
  db.delete(user)
  db.commit()
  
  return Response(status_code=204)

@app.patch("/auth/user")
def update(dto: UserUpdateSchema, id: int = Query(None), db: Session = Depends(get_db)):
  user = find_user_id(id, db)
  if(not user):
    raise HTTPException(400, detail={"error": "usuário não encontrado"})
  
  if(dto.password != dto.confirm_password):
    raise HTTPException(status_code=422, detail={"error": "password e comfirm_password não são compatíveis"})
  if(find_by_login(dto.login, db) and (id != user.id)):
    raise HTTPException(status_code=400, detail={"error": "login já cadastrado."})
  
  db.query(User).filter(User.id == id).update(
    {**dto.model_dump(exclude={"confirm_password"}, exclude_none=True)}, 
    synchronize_session="fetch"
  )
  
  db.commit()
  db.refresh(user)
  return user
# ROTA PARA CONVERSAR COM OUTRO USUÁRIO
db_chats = Banco("chats")

class InitChat(BaseModel):
  id_remetente: int 
  id_destinatario: int

class Message(BaseModel):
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

@app.post("/chat/{id_chat}")
def send_message(message: Message, id_chat: str):
  
  if(not os.path.exists(f"db/{id_chat}.json")):
    raise HTTPException(400, detail={"error": "chat não existe"})
  
  db_chat = Banco(id_chat)
  chat = db_chats.select(lambda el: el["id_chat"] == id_chat)

  
  if(not(chat)):
    raise HTTPException(status_code=400, detail={"error": "chat não encontrado"})
  
  chat = chat[0]  
  if((chat["id_remetente"]==message.id_remetente) or (chat["id_destinatario"]==message.id_remetente)):
  
    db_chat.insert({
      "mensagem": message.message,
      "remetente": message.id_remetente
    })
    return Response(status_code=200, content="Mensagem enviada com sucesso!")
    
  raise HTTPException(status_code=400, detail={"error": "chat não encontrado"})

@app.get("/chat/{id_chat}")
def view_message(id_chat: str):
  db_chat = Banco(id_chat)
  return db_chat.select()