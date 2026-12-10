from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Depends, HTTPException
from celery.result import AsyncResult
from tasks import send_welcome_email , celery_app
import redis.asyncio as redis
import json
from redis.exceptions import RedisError
import os 


REDIS_HOST = os.getenv("REDIS_HOST", "localhost")

FAKE_DB = {1: {"id": 1, "name": "laptop", "price": 1100}}

r = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = redis.Redis(
            host= REDIS_HOST,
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

async def rate_limiter(request: Request, r:redis.Redis = Depends(get_redis)):
    client_ip = request.client.host
    endpoint = request.url.path
    key = f"rate_limiter:{endpoint}:{client_ip}"

    count = await r.incr(key)

    if count == 1:
        await r.expire(key, 60)

    if count > 5:
        raise HTTPException(status_code=429, detail="Too many Request")

@app.get("/visit", dependencies= [Depends(rate_limiter)])
async def count_visit(r: redis.Redis = Depends(get_redis)):
    try:
        visits = await r.incr("page_visits")
        return {"page visits": visits}
    except RedisError:
        return {"error": "Visit counter unavailable"}

@app.get("/products/{product_id}", dependencies= [Depends(rate_limiter)])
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

@app.post("/signup")
async def signup(email: str):
    task = send_welcome_email.delay(email)
    return {"message": "Request submitted", "task_id": task.id}

@app.get("/tasks/{task_id}")
async def get_task_status(task_id: str):
    task_result = AsyncResult(task_id, app=celery_app)
    return {
        "task_id": task_id,
        "status": task_result.status,
        "result": task_result.result,
    }