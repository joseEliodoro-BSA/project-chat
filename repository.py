from typing import Callable
import json


class Banco:
  def __init__(self, table: str):
    self.table: str = f"{table}.json"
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
    

    
if(__name__ == "__main__"):
  users = Banco("users")
  CHAT = Banco("CHAT")
  users.insert({"login": "jose", "password": "1234", "role": 1})
  users.insert({"login": "carlos", "password": "1234", "role": 1})
  users.insert({"login": "admin", "password": "1234", "role": 0})
  
  print(users.select(lambda el: el["role"] == 1))

  