"""Shared pytest fixtures for the FitTrack test suite."""
import os

os.environ.setdefault("SECRET_KEY", "test-secret-key-not-for-production")
os.environ.setdefault("TOKEN_ENCRYPTION_KEY", "M-JQ111VZynL9k1VaKbeb7Wao6ezczx9NHGgdq0hgwY=")

import pytest

from app import create_app
from app.extensions import db as _db
from app.models.user import User


@pytest.fixture
def app():
    app = create_app("testing")
    with app.app_context():
        _db.create_all()
        yield app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def test_user(app):
    user = User(username="testuser", email="test@example.com")
    user.set_password("correct-password-123")
    _db.session.add(user)
    _db.session.commit()
    return user


@pytest.fixture
def auth_client(client, test_user):
    client.post(
        "/auth/login",
        data={"email": "test@example.com", "password": "correct-password-123"},
        follow_redirects=True,
    )
    return client
