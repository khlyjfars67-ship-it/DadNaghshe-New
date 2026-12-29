from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel, Field
from .db import connect
from .security import hash_password, verify_password, issue_token, token_user
from .config import *
from .catalog import BUILDINGS
from .service import status, get_player, can_attack, build

router=APIRouter(prefix="/api")

def auth(authorization):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401,"ابتدا وارد حساب شوید")
    uid=token_user(authorization[7:])
    if not uid: raise HTTPException(401,"نشست نامعتبر است")
    return uid

class Credentials(BaseModel):
    username:str=Field(min_length=3,max_length=24,pattern=r"^[\w-]+$")
    password:str=Field(min_length=8,max_length=128)
class Join(BaseModel):
    server:int=Field(ge=1,le=4)
    country:str=Field(min_length=2,max_length=60)
class War(BaseModel):
    server:int=Field(ge=1,le=4)
    defender:str
class Buy(BaseModel):
    server:int=Field(ge=1,le=4)
    item_key:str
    quantity:int=Field(ge=1,le=1000)
class Build(BaseModel):
    server:int=Field(ge=1,le=4)
    kind:str
class AddEquipment(BaseModel):
    key:str=Field(min_length=2,max_length=32,pattern=r"^[a-z0-9_]+$")
    name:str=Field(min_length=2,max_length=60)
    cost:int=Field(gt=0,le=100000000)

@router.get("/status")
def game_status():
    return {"online":True,"game":"داد نقشه",**status(),"servers":[1,2,3,4]}

@router.get("/creator")
def creator():
    return {"creator":CREATOR_NAME}

@router.post("/register")
def register(data:Credentials):
    with connect() as c:
        try:
            cur=c.execute("INSERT INTO accounts(username,password_hash) VALUES(?,?)",
                          (data.username,hash_password(data.password)))
        except Exception: raise HTTPException(409,"نام کاربری قبلاً گرفته شده است")
        return {"token":issue_token(cur.lastrowid),"username":data.username}

@router.post("/login")
def login(data:Credentials):
    with connect() as c:
        row=c.execute("SELECT id,password_hash FROM accounts WHERE username=?",(data.username,)).fetchone()
    if not row or not verify_password(data.password,row["password_hash"]):
        raise HTTPException(401,"نام کاربری یا رمز اشتباه است")
    return {"token":issue_token(row["id"]),"username":data.username}

@router.post("/world/join")
def join(data:Join,authorization:str|None=Header(default=None)):
    uid=auth(authorization)
    with connect() as c:
        try:
            c.execute("INSERT INTO players(account_id,server,country,money,industry,food,oil) VALUES(?,?,?,?,?,?,?)",
              (uid,data.server,data.country,STARTING_MONEY,STARTING_INDUSTRY,STARTING_FOOD,STARTING_OIL))
        except Exception: raise HTTPException(409,"شما یا کشور انتخابی در این سرور قبلاً ثبت شده‌اید")
    return {"message":"وارد سرور شدید"}

@router.get("/me/{server}")
def me(server:int,authorization:str|None=Header(default=None)):
    uid=auth(authorization); p=get_player(uid,server)
    if not p: raise HTTPException(404,"ابتدا وارد سرور شوید")
    return p

@router.get("/players/{server}")
def players(server:int):
    with connect() as c:
        rows=c.execute("SELECT a.username,p.country FROM players p JOIN accounts a ON a.id=p.account_id WHERE p.server=?",(server,)).fetchall()
    return [dict(x) for x in rows]

@router.post("/war/declare")
def declare_war(data:War,authorization:str|None=Header(default=None)):
    uid=auth(authorization)
    with connect() as c:
        target=c.execute("SELECT id FROM accounts WHERE username=?",(data.defender,)).fetchone()
        mine=c.execute("SELECT 1 FROM players WHERE account_id=? AND server=?",(uid,data.server)).fetchone()
        theirs=c.execute("SELECT 1 FROM players WHERE account_id=? AND server=?",(target["id"],data.server)).fetchone() if target else None
        if not target or not mine or not theirs: raise HTTPException(400,"دشمن در همین سرور پیدا نشد")
        if target["id"]==uid: raise HTTPException(400,"اعلان جنگ به خودتان ممکن نیست")
        c.execute("INSERT OR IGNORE INTO wars(server,attacker,defender) VALUES(?,?,?)",(data.server,uid,target["id"]))
    return {"message":"اعلان جنگ ثبت شد"}

@router.get("/can-attack/{server}/{defender}")
def attack_check(server:int,defender:str,authorization:str|None=Header(default=None)):
    uid=auth(authorization)
    return {"allowed":can_attack(uid,server,defender)}

@router.get("/market")
def market():
    with connect() as c:
        rows=c.execute("SELECT item_key,name,cost FROM creator_equipment WHERE active=1 ORDER BY cost").fetchall()
    return [dict(r) for r in rows]

@router.post("/market/buy")
def buy(data:Buy,authorization:str|None=Header(default=None)):
    uid=auth(authorization)
    with connect() as c:
        item=c.execute("SELECT cost FROM creator_equipment WHERE item_key=? AND active=1",(data.item_key,)).fetchone()
        p=c.execute("SELECT money FROM players WHERE account_id=? AND server=?",(uid,data.server)).fetchone()
        if not item or not p: raise HTTPException(404,"تجهیزات یا بازیکن پیدا نشد")
        total=item["cost"]*data.quantity
        if p["money"]<total: raise HTTPException(400,"پول کافی نیست")
        c.execute("UPDATE players SET money=money-? WHERE account_id=? AND server=?",(total,uid,data.server))
        c.execute("""INSERT INTO inventory(account_id,server,item_key,quantity) VALUES(?,?,?,?)
          ON CONFLICT(account_id,server,item_key) DO UPDATE SET quantity=quantity+excluded.quantity""",
          (uid,data.server,data.item_key,data.quantity))
    return {"message":"خرید انجام شد","total":total}

@router.get("/inventory/{server}")
def inventory(server:int,authorization:str|None=Header(default=None)):
    uid=auth(authorization)
    with connect() as c:
        rows=c.execute("SELECT item_key,quantity FROM inventory WHERE account_id=? AND server=?",(uid,server)).fetchall()
    return [dict(r) for r in rows]

@router.get("/buildings")
def building_catalog():
    return BUILDINGS

@router.post("/build")
def build_route(data:Build,authorization:str|None=Header(default=None)):
    uid=auth(authorization); ok,msg=build(uid,data.server,data.kind)
    if not ok: raise HTTPException(400,msg)
    return {"message":msg}

@router.get("/my-buildings/{server}")
def my_buildings(server:int,authorization:str|None=Header(default=None)):
    uid=auth(authorization)
    with connect() as c:
        rows=c.execute("SELECT kind,level FROM buildings WHERE account_id=? AND server=?",(uid,server)).fetchall()
    return [dict(x) for x in rows]

@router.post("/creator/equipment")
def creator_add_equipment(data:AddEquipment,authorization:str|None=Header(default=None)):
    uid=auth(authorization)
    with connect() as c:
        account=c.execute("SELECT username,is_creator FROM accounts WHERE id=?",(uid,)).fetchone()
        creator_user=__import__("os").getenv("CREATOR_USERNAME","")
        if not account or (not account["is_creator"] and account["username"]!=creator_user):
            raise HTTPException(403,"دسترسی سازنده ندارید")
        try:
            c.execute("INSERT INTO creator_equipment(item_key,name,cost) VALUES(?,?,?)",(data.key,data.name,data.cost))
        except Exception: raise HTTPException(409,"شناسه تجهیزات تکراری است")
    return {"message":"تجهیزات اضافه شد"}
