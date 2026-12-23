import logging, os, secrets, sqlite3, time
from contextlib import contextmanager
from uuid import uuid4, UUID
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ConfigDict, StrictBool
from model import ROOT, config, predict
from pathlib import Path

path = Path(os.getenv("DB_PATH", ROOT / "storage/cloud.db"))
path.parent.mkdir(exist_ok=True, parents=True)
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@contextmanager
def db():
    try:
        con = sqlite3.connect(path, timeout=5)
        try:
            con.row_factory = sqlite3.Row
            with con:
                yield con
        finally:
            con.close()
    except sqlite3.Error:
        logging.exception("Storage failure")
        raise HTTPException(503, "Storage unavailable")


with db() as c:
    c.executescript("""PRAGMA journal_mode=WAL;
 CREATE TABLE IF NOT EXISTS events(
 id TEXT PRIMARY KEY, sid TEXT NOT NULL, topic TEXT, score REAL,
 ms REAL, vote INTEGER, created TEXT DEFAULT CURRENT_TIMESTAMP);
 CREATE INDEX IF NOT EXISTS session_idx ON events(sid);""")


@app.middleware("http")
async def headers(request, call_next):
    res = await call_next(request)
    res.headers.update(
        {
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
        }
    )
    return res


class Query(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    message: str = Field(min_length=1, max_length=600)
    session: UUID


class Vote(BaseModel):
    id: UUID
    session: UUID
    positive: StrictBool


@app.get("/health")
def health():
    with db() as c:
        c.execute("select 1 from events limit 1")
    return {"status": "ok"}


@app.get("/api/config")
def settings():
    return config


@app.post("/api/chat")
def chat(q: Query):
    start = time.perf_counter()
    sid = str(q.session)
    with db() as c:
        last = c.execute(
            "select topic from events where sid=? and created>=datetime('now','-15 minutes') order by rowid desc limit 1",
            (sid,),
        ).fetchone()
        topic, score, answer = predict(q.message, last[0] if last else None)
        ms = round((time.perf_counter() - start) * 1000, 3)
        key = str(uuid4())
        c.execute(
            "insert into events(id,sid,topic,score,ms) values(?,?,?,?,?)",
            (key, sid, topic, score, ms),
        )
    return dict(id=key, topic=topic, confidence=score, answer=answer, ms=ms)


@app.post("/api/feedback")
def feedback(v: Vote):
    with db() as c:
        if not c.execute(
            "update events set vote=? where id=? and sid=?",
            (v.positive, str(v.id), str(v.session)),
        ).rowcount:
            raise HTTPException(404, "Interaction unavailable")
    return {"saved": True}


@app.get("/api/analytics")
def analytics(auth: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    token = os.getenv("ADMIN_TOKEN", "")
    if len(token) < 24 or not secrets.compare_digest(
        auth.credentials.encode(), token.encode()
    ):
        raise HTTPException(403, "Access denied")
    with db() as c:

        def rows(sql):
            return [dict(row) for row in c.execute(sql)]

        c.execute("BEGIN")  # Keep all dashboard counts on the same snapshot.
        totals = rows("""select count(distinct sid) conversations,count(*) queries,
  avg(ms) latency,count(case when topic!='unknown' then 1 end) matched,
  count(case when topic='unknown' then 1 end) unmatched,avg(score) confidence,
  count(case when vote=1 then 1 end) positive,count(case when vote=0 then 1 end) negative from events""")[
            0
        ]
        return dict(
            totals=totals,
            topics=rows(
                "select topic,count(*) queries from events where topic!='unknown' group by topic order by queries desc"
            ),
            daily=rows(
                "select date(created) day,count(*) queries from events group by day order by day desc limit 30"
            ),
            recent=rows(
                "select created,topic,round(score,3) confidence,ms,vote from events order by rowid desc limit 20"
            ),
        )


app.mount("/", StaticFiles(directory=ROOT / "web", html=True))
