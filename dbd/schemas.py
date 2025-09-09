from typing import Optional

from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class User(BaseModel):
    email: EmailStr | None = Field(default=None)
    created: Optional[datetime] = datetime.now()
    password: Optional[str] = ""


class UserId(User):
    id: int

    model_config = {
        "from_attributes": True  # <- важно для from_orm / from_attributes
    }
