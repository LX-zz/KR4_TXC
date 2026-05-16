import pytest

from app.main import reset_users_storage


@pytest.fixture(autouse=True)
def clean_user_storage():
    reset_users_storage()
    yield
    reset_users_storage()

