import redis

r = redis.Redis(
    host= "localhost",
    port= 6379,
    db= 0,
    decode_responses=True
)

r.set("username", "shayan")
name = r.get("username")

print(name)