from fastapi import status


class CustomExceptionA(Exception):
    status_code = status.HTTP_400_BAD_REQUEST
    error_code = "number_too_small"

    def __init__(self, actual: int, minimum: int = 10) -> None:
        self.message = f"Number must be at least {minimum}"
        self.details = {"minimum": minimum, "actual": actual}


class CustomExceptionB(Exception):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = "resource_not_found"

    def __init__(self, resource_id: str) -> None:
        self.message = f"Resource '{resource_id}' was not found"
        self.details = {"resource_id": resource_id}

