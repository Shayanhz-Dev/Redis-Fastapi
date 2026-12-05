from contextlib import asynccontextmanager
from fastapi import FastAPI
import redis.asyncio as redis


r = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global r 
    r = redis.Redis(
        host= "localhost",
        port= 6379,
        db= 0,
        decode_responses=True
    )
    yield
    await r.aclose()

app = FastAPI(lifespan=lifespan)

@app.get("/visit")
async def count_visit():
    visits = await r.incr("page_visits")

    return {"visits": visits}
