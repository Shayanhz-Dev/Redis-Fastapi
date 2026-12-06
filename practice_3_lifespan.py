from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Depends
import redis.asyncio as redis
import json
from redis.exceptions import RedisError

FAKE_DB = {1: {"id": 1, "name": "laptop", "price": 1100}}

r = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = redis.Redis(
            host= "localhost",
            port= 6379,
            db= 0,
            decode_responses=True,
            socket_connect_timeout=2,
            socket_timeout=2
    )
    yield
    await app.state.redis.aclose()

app = FastAPI(lifespan=lifespan)

def get_redis(request: Request) -> redis.Redis:
    return request.app.state.redis

@app.get("/visit")
async def count_visit(r: redis.Redis = Depends(get_redis)):
    try:
        visits = await r.incr("page_visits")
        return {"visits": visits}
    except RedisError:
        return {"error": "Visit counter unavailable"}

@app.get("/products/{product_id}")
async def get_product(product_id: int, r: redis.Redis = Depends(get_redis)):
    key = f"product:{product_id}"
    try:
        cached = await r.get(key)

        if cached:
            return {"source": "redis", "data": json.loads(cached)}
    except RedisError:
        pass

    product = FAKE_DB.get(product_id)
    try:
        await r.set(key, json.dumps(product), ex=60)
    except RedisError:
        pass
    return {"source": "db", "data": product}

@app.put("/products/{product_id}")
async def update_price(product_id: int,new_price:int, r: redis.Redis = Depends(get_redis)):
    FAKE_DB[product_id]["price"] = new_price
    try:
        await r.delete(f"product:{product_id}")
    except RedisError:
        pass
    return {"status": "updated", "new_price": new_price}