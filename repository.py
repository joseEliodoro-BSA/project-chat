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
    new_entity = {**{"id": len(DB)}, **data}
    DB.append(new_entity)
    self.save(DB)
    return new_entity
    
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
    
  def update(self, id: int, data: dict):
    DB = self.select()
    result = None
    for i, item in enumerate(DB):
      if(item.get("id") == id):
        item.update(data)
        DB[i] = item
        result = item
        break
    self.save(DB)
    return result
    
  def find_id(self, id: int):
    with open(self.table, "r") as obj:
      SELECT: list = json.load(obj)
    user = list(filter(lambda el: el["id"]==id, SELECT))
    if not(user):
      return None
    return user[0]