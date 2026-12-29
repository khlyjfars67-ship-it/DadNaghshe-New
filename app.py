from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from game.api import router
from game.db import init_db

app = FastAPI(title="داد نقشه", version="1.0.0")
init_db()
app.include_router(router)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def index():
    return FileResponse("index.html")

@app.get("/health")
def health():
    return {"ok": True, "game": "داد نقشه"}
