from fastapi import FastAPI
import os
app = FastAPI()


@app.get("/")
def index():
    return {"framework":"fastapi","greeting":os.getenv("GREETING","hello")}
