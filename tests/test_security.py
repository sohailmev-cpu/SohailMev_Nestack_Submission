
def register_user(client, username, password="StrongPass123"):
    return client.post(
        "/register",
        json={"username": username, "password": password}
    )


def login_user(client, username, password="StrongPass123"):
    return client.post(
        "/login",
        json={"username": username, "password": password}
    )


def create_record(client, token, title="Test Record", body="Test Body"):
    return client.post(
        "/records",
        headers={"Authorization": f"Bearer {token}"},
        json={"title": title, "body": body}
    )


def test_user_can_register_and_login(client):
    response = register_user(client, "user_one")
    assert response.status_code == 201

    login_response = login_user(client, "user_one")
    assert login_response.status_code == 200
    assert "session_token" in login_response.json()


def test_user_cannot_read_another_users_record(client):
    register_user(client, "user_one")
    register_user(client, "user_two")

    token_one = login_user(client, "user_one").json()["session_token"]
    token_two = login_user(client, "user_two").json()["session_token"]

    record_response = create_record(client, token_one)
    assert record_response.status_code == 201

    record_id = record_response.json()["record_id"]

    read_response = client.get(
        f"/records/{record_id}",
        headers={"Authorization": f"Bearer {token_two}"}
    )

    assert read_response.status_code == 404


def test_user_can_read_own_record(client):
    register_user(client, "user_one")

    token = login_user(client, "user_one").json()["session_token"]

    record_response = create_record(client, token)
    record_id = record_response.json()["record_id"]

    read_response = client.get(
        f"/records/{record_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert read_response.status_code == 200


def test_login_lockout_after_five_failed_attempts(client):
    register_user(client, "lockout_user")

    for attempt in range(5):
        response = login_user(
            client,
            "lockout_user",
            password="WrongPassword123"
        )

    assert response.status_code == 429

    correct_login = login_user(client, "lockout_user")
    assert correct_login.status_code == 429


def test_record_creation_requires_authentication(client):
    response = client.post(
        "/records",
        json={"title": "Unauthorized", "body": "Should not be created"}
    )

    assert response.status_code == 401

def test_admin_can_read_another_users_record(client):
    from app.database import get_connection

    # Register two users
    register_user(client, "record_owner")
    register_user(client, "admin_user")

    # Promote admin_user directly in the isolated test database
    with get_connection() as connection:
        connection.execute(
            "UPDATE users SET role = ? WHERE username = ?",
            ("admin", "admin_user")
        )
        connection.commit()

    # Log in both users
    owner_token = login_user(
        client, "record_owner"
    ).json()["session_token"]

    admin_token = login_user(
        client, "admin_user"
    ).json()["session_token"]

    # Owner creates a record
    record_response = create_record(client, owner_token)
    assert record_response.status_code == 201

    record_id = record_response.json()["record_id"]

    # Admin reads the owner's record
    admin_read_response = client.get(
        f"/records/{record_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert admin_read_response.status_code == 200

def test_user_cannot_register_with_admin_role(client):
    response = client.post(
        "/register",
        json={
            "username": "role_attacker",
            "password": "StrongPass123",
            "role": "admin"
        }
    )

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "Users cannot assign their own role."
    )

def test_registration_missing_password_returns_400(client):
    response = client.post(
        "/register",
        json={"username": "missing_pass"}
    )

    assert response.status_code == 400


def test_registration_wrong_data_type_returns_400(client):
    response = client.post(
        "/register",
        json={
            "username": 12345,
            "password": "StrongPass123"
        }
    )

    assert response.status_code == 400


def test_oversized_record_title_returns_400(client):
    register_user(client, "validation_user")

    token = login_user(
        client, "validation_user"
    ).json()["session_token"]

    response = create_record(
        client,
        token,
        title="A" * 101,
        body="Test body"
    )

    assert response.status_code == 400


def test_oversized_record_body_returns_400(client):
    register_user(client, "body_validation_user")

    token = login_user(
        client, "body_validation_user"
    ).json()["session_token"]

    response = create_record(
        client,
        token,
        title="Valid title",
        body="A" * 5001
    )

    assert response.status_code == 400
