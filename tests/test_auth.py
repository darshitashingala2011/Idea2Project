from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

# Importing required testing tools is not needed here
# because the client fixture comes from conftest.py.


# TEST 1: Check successful user registration
def test_register_user(client):

    # Send registration details to the API
    response = client.post(
        "/register",
        json={
            "name": "Test User",
            "email": "testuser@example.com",
            "password": "testpassword"
        }
    )

    # Check that registration was successful
    assert response.status_code == 201
    assert response.json()["message"] == "User registered successfully!"


# TEST 2: Check duplicate email registration
def test_register_duplicate_email(client):

    # Prepare user details
    user_data = {
        "name": "Test User",
        "email": "test@example.com",
        "password": "Test@123"
    }

    # Register the user for the first time
    first_response = client.post("/register", json=user_data)

    # First registration should succeed
    assert first_response.status_code == 201

    # Try registering again with the same email
    response = client.post("/register", json=user_data)

    # API should reject duplicate email
    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"


# TEST 3: Check successful user login
def test_login_user(client):

    # Register a user before testing login
    client.post(
        "/register",
        json={
            "name": "Test User",
            "email": "login@example.com",
            "password": "Test@123"
        }
    )

    # Send correct login credentials
    response = client.post(
        "/login",
        data={
            "username": "login@example.com",
            "password": "Test@123"
        }
    )

    # Check successful login and token response
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


# TEST 4: Check login with an incorrect password
def test_login_wrong_password(client):

    # Register a user first
    client.post(
        "/register",
        json={
            "name": "Test User",
            "email": "wrongpass@example.com",
            "password": "Test@123"
        }
    )

    # Try login with an incorrect password
    response = client.post(
        "/login",
        data={
            "username": "wrongpass@example.com",
            "password": "WrongPassword"
        }
    )

    # API should reject the incorrect password
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid Password"


# TEST 5: Check login with an unregistered email
def test_login_user_not_found(client):

    # Try login without registering this email
    response = client.post(
        "/login",
        data={
            "username": "unknown@example.com",
            "password": "Test@123"
        }
    )

    # API should report that the user does not exist
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


# TEST 6: Check registration when name is missing
def test_register_missing_name(client):

    # Send registration details without the name field
    response = client.post(
        "/register",
        json={
            "email": "missingname@example.com",
            "password": "Test@123"
        }
    )

    # API should reject the incomplete request
    assert response.status_code == 422


# TEST 7: Check registration when email is missing
def test_register_missing_email(client):

    # Send registration details without the email field
    response = client.post(
        "/register",
        json={
            "name": "Test User",
            "password": "Test@123"
        }
    )

    # API should reject the incomplete request
    assert response.status_code == 422


# TEST 8: Check registration when password is missing
def test_register_missing_password(client):

    # Send registration details without the password field
    response = client.post(
        "/register",
        json={
            "name": "Test User",
            "email": "missingpass@example.com"
        }
    )

    # API should reject the incomplete request
    assert response.status_code == 422


# TEST 9: Check login when username is missing
def test_login_missing_username(client):

    # Send login request without username
    response = client.post(
        "/login",
        data={
            "password": "Test@123"
        }
    )

    # API should reject the incomplete request
    assert response.status_code == 422


# TEST 10: Check login when password is missing
def test_login_missing_password(client):

    # Send login request without password
    response = client.post(
        "/login",
        data={
            "username": "test@example.com"
        }
    )

    # API should reject the incomplete request
    assert response.status_code == 422


# TEST 11: Check that the login access token is not empty
def test_login_token_not_empty(client):

    # Register a user before testing the token
    client.post(
        "/register",
        json={
            "name": "Test User",
            "email": "token@example.com",
            "password": "Test@123"
        }
    )

    # Login using correct credentials
    response = client.post(
        "/login",
        data={
            "username": "token@example.com",
            "password": "Test@123"
        }
    )

    # Check that the API returns a non-empty access token
    assert response.status_code == 200
    assert response.json()["access_token"] != ""
