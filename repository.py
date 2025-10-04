from typing import Callable
import os
import json


class Banco:
  def __init__(self, table: str):
    self.table: str = f"db/{table}.json"
    if(not(os.path.exists("db"))):
      os.mkdir("db")
    if(not(os.path.exists(self.table))):
      self.save([])
    
  def select(self, fn: Callable=None) -> list:
    with open(self.table, "r") as obj:
      SELECT: list = json.load(obj)
    if fn:
      return list(filter(fn, SELECT)).copy()
    return SELECT.copy()

  def insert(self, data: dict):
    DB = self.select()
    DB.append({**{"id": len(DB)}, **data})
    self.save(DB)
    
  def save(self, data: dict):
    with open(self.table, "w") as obj:
      obj.write(json.dumps(data))

  def delete(self, id: int=None,fn: Callable=None):
    DB = self.select()

    if id:
      result = list(filter(lambda el: el["id"] != id, DB))
    elif fn:
      result = list(filter(fn, DB))
    else:
      result = DB
      
    self.save(result)
    
if(__name__ == "__main__"):
  users = Banco("users")
  CHAT = Banco("CHAT")
  users.insert({"login": "jose", "password": "1234", "role": 1})
  users.insert({"login": "carlos", "password": "1234", "role": 1})
  users.insert({"login": "admin", "password": "1234", "role": 0})
  
  print(users.select(lambda el: el["role"] == 1))
  
  print(users.select())
  users.delete(1)
  print(users.select())
  