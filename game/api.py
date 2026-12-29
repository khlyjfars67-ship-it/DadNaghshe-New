from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from game.engine import GameEngine

router = APIRouter(prefix="/api", tags=["game"])

engine = GameEngine()


class PlayerCreate(BaseModel):
    username: str
    country: str


class BuildingCreate(BaseModel):
    username: str
    building: str
    money_cost: int
    industry_cost: int


class WarCreate(BaseModel):
    attacker: str
    defender: str
    @router.get("/status")
def game_status():
    return engine.get_status()


@router.post("/players")
def create_player(data: PlayerCreate):
    if not engine.add_player(data.username, data.country):
        raise HTTPException(400, "Player already exists")

    return {"message": "Player created"}


@router.get("/players/{username}")
def get_player(username: str):
    player = engine.get_player(username)

    if not player:
        raise HTTPException(404, "Player not found")

    return player
    @router.post("/build")
def build(data: BuildingCreate):
    result = engine.build(
        data.username,
        data.building,
        data.money_cost,
        data.industry_cost
    )

    if not result:
        raise HTTPException(400, "Not enough resources or player not found")

    return {"message": "Building completed"}


@router.post("/war")
def declare_war(data: WarCreate):
    if not engine.declare_war(data.attacker, data.defender):
        raise HTTPException(400, "Invalid war")

    return {"message": "War declared"}


@router.get("/can-attack/{attacker}/{defender}")
def can_attack(attacker: str, defender: str):
    return {
        "allowed": engine.can_attack(attacker, defender)
    }
