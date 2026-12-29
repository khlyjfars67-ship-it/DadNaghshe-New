from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from game.api import router as game_router

app = FastAPI(title="داد نقشه")

CREATOR_NAME = "ابوالفضل دادستان"

app.include_router(game_router)

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def home():
    return FileResponse("index.html")


@app.get("/api/creator")
def creator():
    return {
        "creator": CREATOR_NAME
    }
