"""Tests for registration, login, logout, and auth-protected routes."""


def test_register_creates_user_and_logs_in(client, app):
    resp = client.post(
        "/auth/register",
        data={
            "username": "newperson",
            "email": "newperson@example.com",
            "password": "supersecure1",
            "confirm_password": "supersecure1",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200

    from app.models.user import User
    with app.app_context():
        assert User.query.filter_by(email="newperson@example.com").first() is not None


def test_register_rejects_duplicate_email(client, test_user):
    resp = client.post(
        "/auth/register",
        data={
            "username": "someoneelse",
            "email": "test@example.com",  # already taken by test_user fixture
            "password": "supersecure1",
            "confirm_password": "supersecure1",
        },
    )
    assert b"already exists" in resp.data


def test_login_with_correct_credentials_succeeds(client, test_user):
    resp = client.post(
        "/auth/login",
        data={"email": "test@example.com", "password": "correct-password-123"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Dashboard" in resp.data or b"dashboard" in resp.data.lower()


def test_login_with_wrong_password_fails(client, test_user):
    resp = client.post(
        "/auth/login",
        data={"email": "test@example.com", "password": "wrong-password"},
    )
    assert b"Invalid email or password" in resp.data


def test_dashboard_requires_login(client):
    resp = client.get("/dashboard", follow_redirects=True)
    assert b"Log In" in resp.data or b"Welcome back" in resp.data


def test_logout_clears_session(auth_client):
    resp = auth_client.get("/auth/logout", follow_redirects=True)
    assert resp.status_code == 200

    protected = auth_client.get("/dashboard", follow_redirects=False)
    assert protected.status_code == 302  # redirected to login
