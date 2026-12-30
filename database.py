"""Every read and mutation is scoped to a random browser-session identifier."""
import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path

@contextmanager
def connection(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    try:
        with db:
            yield db
    finally:
        db.close()

def init(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with connection(path) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            input_type TEXT NOT NULL, job_text TEXT NOT NULL,
            score INTEGER NOT NULL, risk_level TEXT NOT NULL,
            reasons_json TEXT NOT NULL, ai_response_json TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            owner TEXT NOT NULL)""")
        db.execute("CREATE INDEX IF NOT EXISTS history_by_owner ON analyses(owner,id)")

def save(path, owner, kind, text, result, ai):
    with connection(path) as db:
        return db.execute("""INSERT INTO analyses
            (owner,input_type,job_text,score,risk_level,reasons_json,ai_response_json)
            VALUES(?,?,?,?,?,?,?)""", (owner,kind,text,result["score"],result["risk_level"],
            json.dumps(result),json.dumps(ai) if ai else None)).lastrowid

def get(path, owner, key):
    with connection(path) as db:
        row = db.execute("SELECT * FROM analyses WHERE owner=? AND id=?", (owner,key)).fetchone()
        if row:
            return dict(dict(row), result=json.loads(row["reasons_json"]),
                        ai=json.loads(row["ai_response_json"] or "null"))

def history(path, owner, query="", level=""):
    with connection(path) as db:
        return db.execute("""SELECT id, input_type, substr(job_text,1,110) AS preview,
            created_at, score, risk_level FROM analyses WHERE owner=?
            AND instr(lower(job_text),lower(?))>0 AND (?='' OR risk_level=?) ORDER BY id DESC""",
            (owner,query,level,level)).fetchall()

def delete(path, owner, key):
    with connection(path) as db:
        return db.execute("DELETE FROM analyses WHERE owner=? AND id=?", (owner,key)).rowcount

def clear(path, owner):
    with connection(path) as db:
        db.execute("DELETE FROM analyses WHERE owner=?", (owner,))
