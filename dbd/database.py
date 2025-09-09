import asyncio
import json
import logging

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel
from sqlalchemy import delete, insert, select, update, VARCHAR
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
from sqlalchemy.sql import ClauseElement, Executable, text

from dbd.models import Users
from dbd.schemas import UserId

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

log = logging.getLogger("app")


class DbMain:
    def __init__(self) -> None:
        self.engine = create_async_engine(
            "postgresql+asyncpg://user:password@0.0.0.0:5432/di",
        )
        self.data_class = None
        self._session_factory = sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

    async def get_db_session(self):
        AsyncSessionLocal = async_sessionmaker(self.engine, expire_on_commit=False)
        async with AsyncSessionLocal() as session:
            return session

    async def request(self, statement: ClauseElement | Executable) -> Optional[List[dict]]:
        async with await self.get_db_session() as db:
            async with db.begin():
                await db.execute(text("SET search_path TO di"))
                result = await db.execute(statement)
                rows = [list(r.values())[0] for r in result.mappings().all()]
                return rows

    async def result_list(self, res: Optional[List[BaseModel]], data_class) -> Optional[List[BaseModel]]:
        if res:
            result_ = [data_class.from_orm(r) for r in res]
            return result_

    async def result_one(self, statement: ClauseElement | Executable, data_class: BaseModel) -> Optional[BaseModel]:
        res = await self.request(statement)
        result_list = await self.result_list(res, data_class)
        return result_list[0] if result_list else None


class DbQueryMixin:
    async def get_user_by_email(self, email: str) -> UserId:   
        statement = select(Users).where(Users.email == email)
        result_ = await self.result_one(statement, UserId)
        return result_


class DbQuery(DbMain, DbQueryMixin):
    ...



