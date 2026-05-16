from itertools import count
from threading import Lock
from typing import Optional, Union

from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.exceptions import CustomExceptionA, CustomExceptionB
from app.models import Product
from app.schemas import (
    ErrorResponse,
    ProductOut,
    UserIn,
    UserOut,
    ValidatedUser,
    ValidatedUserResponse,
)


app = FastAPI(title="Control Work 4 API")

db: dict[int, dict[str, Union[int, str]]] = {}
_id_seq = count(start=1)
_id_lock = Lock()

SAMPLE_RESOURCES = {
    "demo": {"id": "demo", "title": "Existing demo resource"},
}


def next_user_id() -> int:
    with _id_lock:
        return next(_id_seq)


def reset_users_storage() -> None:
    global _id_seq
    with _id_lock:
        db.clear()
        _id_seq = count(start=1)


def _error_response(
    status_code: int,
    error_code: str,
    message: str,
    details: Optional[object] = None,
) -> JSONResponse:
    payload = ErrorResponse(
        error_code=error_code,
        message=message,
        details=details,
    )
    return JSONResponse(status_code=status_code, content=payload.model_dump())


@app.exception_handler(CustomExceptionA)
async def handle_custom_exception_a(request, exc: CustomExceptionA) -> JSONResponse:
    print(f"CustomExceptionA: {exc.message}; path={request.url.path}")
    return _error_response(
        exc.status_code,
        exc.error_code,
        exc.message,
        exc.details,
    )


@app.exception_handler(CustomExceptionB)
async def handle_custom_exception_b(request, exc: CustomExceptionB) -> JSONResponse:
    print(f"CustomExceptionB: {exc.message}; path={request.url.path}")
    return _error_response(
        exc.status_code,
        exc.error_code,
        exc.message,
        exc.details,
    )


@app.exception_handler(RequestValidationError)
async def handle_validation_error(request, exc: RequestValidationError) -> JSONResponse:
    print(f"Validation error: path={request.url.path}; errors={exc.errors()}")
    errors = [
        {
            "loc": list(error["loc"]),
            "msg": error["msg"],
            "type": error["type"],
        }
        for error in exc.errors()
    ]
    return _error_response(
        422,
        "validation_error",
        "Request validation failed",
        {"errors": errors},
    )


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(user: UserIn) -> dict[str, Union[int, str]]:
    user_id = next_user_id()
    db[user_id] = user.model_dump()
    return {"id": user_id, **db[user_id]}


@app.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: int) -> dict[str, Union[int, str]]:
    if user_id not in db:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return {"id": user_id, **db[user_id]}


@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int) -> Response:
    if db.pop(user_id, None) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post(
    "/users/validated",
    response_model=ValidatedUserResponse,
    status_code=status.HTTP_201_CREATED,
)
def validate_user_payload(user: ValidatedUser) -> ValidatedUserResponse:
    return ValidatedUserResponse(
        username=user.username,
        age=user.age,
        email=user.email,
        phone=user.phone,
    )


@app.get("/errors/check-number/{number}")
def check_number(number: int) -> dict[str, str]:
    if number < 10:
        raise CustomExceptionA(actual=number)
    return {"message": "Number is valid"}


@app.get("/errors/resources/{resource_id}")
def get_demo_resource(resource_id: str) -> dict[str, str]:
    resource = SAMPLE_RESOURCES.get(resource_id)
    if resource is None:
        raise CustomExceptionB(resource_id=resource_id)
    return resource


@app.get("/products", response_model=list[ProductOut])
def list_products(session: Session = Depends(get_db)) -> list[Product]:
    return list(session.scalars(select(Product).order_by(Product.id)).all())


@app.get("/products/{product_id}", response_model=ProductOut)
def get_product(product_id: int, session: Session = Depends(get_db)) -> Product:
    product = session.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return product
