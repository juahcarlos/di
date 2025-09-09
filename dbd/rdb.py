import redis.asyncio as redis


async def rd() -> redis.Redis:
    return redis.Redis(host="localhost", port=6379, db=0)