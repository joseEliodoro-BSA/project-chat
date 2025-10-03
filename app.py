from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def hello():
    return {"nome": "jose carlos"}