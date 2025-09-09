import asyncio
import logging
import redis.asyncio as redis
from redis.asyncio.connection import ConnectionPool
from flask import Flask, request, jsonify
from dishka import Provider, Scope, provide, make_container
from dishka.integrations.flask import setup_dishka
from dbd.database import DbQuery


logging.basicConfig(level=logging.DEBUG)
log = logging.getLogger("app")


class DbProvider(Provider):
    @provide(scope=Scope.REQUEST)
    def db_query(self) -> DbQuery:
        return DbQuery()


class RedisProvider(Provider):
    @provide(scope=Scope.APP)
    def redis_client(self) -> redis.Redis:
        pool = ConnectionPool.from_url("redis://localhost:6379/0")
        return redis.Redis(connection_pool=pool)


app = Flask(__name__)


container = make_container(DbProvider(), RedisProvider())
setup_dishka(container, app)


@app.get("/users/me")
async def read_users_me():
    """
    we don't do anything useful with any values here,
    just print the logs that just show us
    if db and redis instaces are working properly
    """
    email = request.args.get("email")
    if not email:
        return "you need to provide proper email address"

    db: DbQuery = DbProvider.db_query(container)
    rdb: redis.Redis = RedisProvider.redis_client(container)

    mail_from_cache = await rdb.get("email")
    log.debug(f"mail_from_cache 1 {mail_from_cache}")

    if not mail_from_cache:
        user = await db.get_user_by_email(email)
        log.debug(f"user {user}")

        # does or not db work, we need to check redis so we use email from parameter
        await rdb.set("email", email)
        await rdb.expire("email", 6)

        mail_from_cache = await rdb.get("email")
        log.debug(f"mail_from_cache 2 {mail_from_cache}")

    if mail_from_cache:
        mail_from_cache = mail_from_cache.decode("utf-8")
        return jsonify({"email": mail_from_cache, "cached": True})

    return jsonify({"email": mail_from_cache, "cached": False})


if __name__ == "__main__":
    app.run(port=8000, debug=True)
