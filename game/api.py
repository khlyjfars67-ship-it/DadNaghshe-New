from fastapi import APIRouter

router = APIRouter(prefix="/api", tags=["game"])

@router.get("/status")
def game_status():
    return {"status": "online", "game": "Dad Naghshe"}
