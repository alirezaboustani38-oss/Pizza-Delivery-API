import uuid
from pathlib import Path

import pytest

from app.api.v1.endpoints.user.schemas import UserSchema, UserBaseSchema, UserCreateSchema


@pytest.fixture(scope='module')
def user_dict():
    file_path = Path(__file__).resolve().parent / 'user'
    lines = file_path.read_text(encoding='utf-8').splitlines()

    username = lines[0].split(':')[1].strip().strip('",')
    password = lines[1].split(':')[1].strip().strip('",')

    return {
        'id': uuid.uuid4(),
        'username': username,
        'password': password,
    }


def test_user_create_schema(user_dict):
    schema = UserCreateSchema(**user_dict)
    assert schema.username == user_dict['username']
    assert not hasattr(schema, 'id')


def test_user_base_schema(user_dict):
    schema = UserBaseSchema(**user_dict)
    assert schema.username == user_dict['username']
    assert not hasattr(schema, 'id')


def test_schema(user_dict):
    schema = UserSchema(**user_dict)
    assert schema.username == user_dict['username']