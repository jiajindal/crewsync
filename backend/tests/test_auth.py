from datetime import timedelta

from app.services import auth

EMAIL = "sam@student.unimelb.edu.au"
PASSWORD = "correct horse"


def register(client, email=EMAIL, password=PASSWORD):
    data = {"name": "Sam", "email": email, "password": password}
    return client.post("/auth/register", json=data)


def verify(client, code, password=PASSWORD):
    data = {"email": EMAIL, "password": password, "code": code}
    return client.post("/auth/verify-email", json=data)


def login(client, password=PASSWORD):
    return client.post("/auth/login", json={"email": EMAIL, "password": password})


def wrong(code):
    return f"{(int(code) + 1) % 1_000_000:06d}"


def test_only_university_emails_can_register(client, codes):
    assert register(client, email="sam@gmail.com").status_code == 422
    assert register(client, email="sam@fakeedu.au").status_code == 422
    assert codes == {}


def test_student_can_register_verify_log_in_and_log_out(client, codes):
    assert register(client).status_code == 201
    assert verify(client, codes[EMAIL]).status_code == 200
    assert login(client).json()["email"] == EMAIL
    assert client.get("/auth/me").status_code == 200

    token = client.cookies["crewsync_session"]
    assert client.post("/auth/logout").status_code == 204
    client.cookies.set("crewsync_session", token)
    assert client.get("/auth/me").status_code == 401


def test_cannot_log_in_before_verifying(client):
    register(client)
    assert login(client).status_code == 403


def test_wrong_password_cannot_log_in(client, codes):
    register(client)
    verify(client, codes[EMAIL])
    assert login(client, password="wrong password").status_code == 401


def test_code_is_blocked_after_five_wrong_guesses(client, codes):
    register(client)
    for _ in range(5):
        assert verify(client, wrong(codes[EMAIL])).status_code == 400
    assert verify(client, codes[EMAIL]).status_code == 400


def test_expired_code_is_rejected(client, codes, monkeypatch):
    monkeypatch.setattr(auth, "CODE_LIFETIME", timedelta(seconds=-1))
    register(client)
    assert verify(client, codes[EMAIL]).status_code == 400


def test_verifying_needs_the_password_that_registered(client, codes):
    register(client)
    assert verify(client, codes[EMAIL], password="someone else").status_code == 400
    assert login(client).status_code == 403


def test_verified_email_cannot_register_again(client, codes):
    register(client)
    verify(client, codes[EMAIL])
    assert register(client, password="attacker password").status_code == 409
    assert login(client).status_code == 200