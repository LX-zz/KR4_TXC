from decimal import Decimal
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, conint, constr


class ErrorResponse(BaseModel):
    error_code: str
    message: str
    details: Optional[Any] = None


class UserIn(BaseModel):
    username: constr(min_length=3, max_length=50)
    age: conint(ge=0, le=120)


class UserOut(BaseModel):
    id: int
    username: str
    age: int


class ValidatedUser(BaseModel):
    username: str
    age: conint(gt=18)
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: Optional[str] = "Unknown"


class ValidatedUserResponse(BaseModel):
    username: str
    age: int
    email: EmailStr
    phone: Optional[str]


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    price: Decimal
    count: int
    description: str
