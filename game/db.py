import os, sqlite3
from pathlib import Path
from .config import SERVER_COUNT

DB_PATH = os.getenv("DATABASE_PATH", "dadnaghshe.db")

def connect():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA journal_mode=WAL")
    return conn

def init_db():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True) if os.path.dirname(DB_PATH) else None
    with connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS accounts(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          username TEXT UNIQUE NOT NULL,
          password_hash TEXT NOT NULL,
          is_creator INTEGER NOT NULL DEFAULT 0,
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS worlds(
          server INTEGER PRIMARY KEY,
          started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS players(
          account_id INTEGER NOT NULL REFERENCES accounts(id),
          server INTEGER NOT NULL REFERENCES worlds(server),
          country TEXT NOT NULL,
          money INTEGER NOT NULL DEFAULT 10000,
          industry INTEGER NOT NULL DEFAULT 500,
          food INTEGER NOT NULL DEFAULT 1000,
          oil INTEGER NOT NULL DEFAULT 500,
          PRIMARY KEY(account_id,server),
          UNIQUE(server,country)
        );
        CREATE TABLE IF NOT EXISTS wars(
          server INTEGER NOT NULL,
          attacker INTEGER NOT NULL REFERENCES accounts(id),
          defender INTEGER NOT NULL REFERENCES accounts(id),
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
          PRIMARY KEY(server,attacker,defender)
        );
        CREATE TABLE IF NOT EXISTS inventory(
          account_id INTEGER NOT NULL REFERENCES accounts(id),
          server INTEGER NOT NULL,
          item_key TEXT NOT NULL,
          quantity INTEGER NOT NULL DEFAULT 0,
          PRIMARY KEY(account_id,server,item_key)
        );
        CREATE TABLE IF NOT EXISTS buildings(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          account_id INTEGER NOT NULL REFERENCES accounts(id),
          server INTEGER NOT NULL,
          kind TEXT NOT NULL,
          level INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS creator_equipment(
          item_key TEXT PRIMARY KEY,
          name TEXT NOT NULL,
          cost INTEGER NOT NULL CHECK(cost>0),
          active INTEGER NOT NULL DEFAULT 1
        );
        """)
        for n in range(1, SERVER_COUNT+1):
            c.execute("INSERT OR IGNORE INTO worlds(server) VALUES(?)", (n,))
        defaults = [
          ("weapon_1","سلاح سطح ۱",100),("weapon_2","سلاح سطح ۲",200),
          ("weapon_3","سلاح سطح ۳",400),("weapon_4","سلاح سطح ۴",800),
          ("weapon_5","سلاح سطح ۵",1600),("infantry","پیاده‌نظام",100),
          ("tank","تانک",500),("artillery","توپخانه",300),("fighter","جنگنده",800)
        ]
        for row in defaults:
            c.execute("INSERT OR IGNORE INTO creator_equipment(item_key,name,cost) VALUES(?,?,?)", row)
