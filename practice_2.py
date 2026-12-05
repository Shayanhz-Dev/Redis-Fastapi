import asyncio
import redis.asyncio as redis

async def main():
    r = redis.Redis(
        host= "localhost",
        port= 6379,
        db= 0,
        decode_responses=True,
    )

    name = await r.get("username")
    print (name)
    await r.aclose()

asyncio.run(main())