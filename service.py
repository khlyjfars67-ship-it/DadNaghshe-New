from .db import connect
from .config import *
from .catalog import BUILDINGS

def public_player(row):
    return dict(row)

def get_player(uid, server):
    with connect() as c:
        row=c.execute("""SELECT a.username,p.country,p.money,p.industry,p.food,p.oil
          FROM players p JOIN accounts a ON a.id=p.account_id
          WHERE p.account_id=? AND p.server=?""",(uid,server)).fetchone()
    return dict(row) if row else None

def can_attack(uid, server, enemy):
    with connect() as c:
        target=c.execute("SELECT id FROM accounts WHERE username=?",(enemy,)).fetchone()
        if not target: return False
        return bool(c.execute("SELECT 1 FROM wars WHERE server=? AND attacker=? AND defender=?",
                              (server,uid,target["id"])).fetchone())

def status():
    with connect() as c:
        return {
          "accounts":c.execute("SELECT COUNT(*) n FROM accounts").fetchone()["n"],
          "players":c.execute("SELECT COUNT(*) n FROM players").fetchone()["n"],
          "servers":SERVER_COUNT
        }

def build(uid,server,kind):
    spec=BUILDINGS.get(kind)
    if not spec: return False,"ساختمان نامعتبر است"
    with connect() as c:
        p=c.execute("SELECT money,industry FROM players WHERE account_id=? AND server=?",(uid,server)).fetchone()
        if not p: return False,"ابتدا وارد سرور شوید"
        if p["money"]<spec["money"] or p["industry"]<spec["industry"]:
            return False,"منابع کافی نیست"
        c.execute("UPDATE players SET money=money-?,industry=industry-? WHERE account_id=? AND server=?",
                  (spec["money"],spec["industry"],uid,server))
        c.execute("INSERT INTO buildings(account_id,server,kind) VALUES(?,?,?)",(uid,server,kind))
    return True,"ساختمان ساخته شد"
