from datetime import datetime

from sqlalchemy import(
    BigInteger,
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    TIMESTAMP,
    VARCHAR,
)
from sqlalchemy.orm import Mapped, declarative_base, mapped_column, relationship
from sqlalchemy.sql import func, text
from sqlalchemy.types import DECIMAL

Base = declarative_base()



class Users(Base):
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True)
    email = Column(VARCHAR(150), default="", nullable=False)
    created = Column(TIMESTAMP, default=datetime.now(), nullable=False)
    password = Column(String(100), default="", nullable=True)

    __table_args__ = (
        Index('id', "id", unique=True),
        Index('users_created', "created"),
    )
