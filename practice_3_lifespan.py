from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Depends
import redis.asyncio as redis
import json

FAKE_DB = {1: {"id": 1, "name": "laptop", "price": 1100}}

r = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = redis.Redis(
            host= "localhost",
            port= 6379,
            db= 0,
            decode_responses=True
    )
    yield
    await app.state.redis.aclose()

app = FastAPI(lifespan=lifespan)

def get_redis(request: Request) -> redis.Redis:
    return request.app.state.redis

@app.get("/visit")
async def count_visit(r: redis.Redis = Depends(get_redis)):
    visits = await r.incr("page_visits")

    return {"visits": visits}

@app.get("/products/{product_id}")
async def get_product(product_id: int, r: redis.Redis = Depends(get_redis)):
    key = f"product:{product_id}"
    cached = await r.get(key)

    if cached:
        return {"source": "redis", "data": json.loads(cached)}

    product = FAKE_DB.get(product_id)

    await r.set(key, json.dumps(product), ex=60)
    return {"source": "db", "data": product}

@app.put("/products/{product_id}")
async def update_price(product_id: int,new_price:int, r: redis.Redis = Depends(get_redis)):
    FAKE_DB[product_id]["price"] = new_price

    await r.delete(f"product:{product_id}")

    return {"status": "updated", "new_price": new_price}