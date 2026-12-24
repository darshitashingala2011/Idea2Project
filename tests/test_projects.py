
# Import TestClient to send requests to our FastAPI application
from fastapi.testclient import TestClient


# Helper function: Register a user and generate JWT authentication headers
def get_auth_headers(client):

    # Register a test user
    client.post(
        "/register",
        json={
            "name": "Project Test User",
            "email": "projecttest@example.com",
            "password": "testpassword"
        }
    )

    # Login using the registered user's credentials
    login_response = client.post(
        "/login",
        data={
            "username": "projecttest@example.com",
            "password": "testpassword"
        }
    )

    # Get the access token from the login response
    token = login_response.json()["access_token"]

    # Return JWT token in Authorization header
    return {"Authorization": f"Bearer {token}"}


# TEST 1: Check successful project creation
def test_create_project(client):

    headers = get_auth_headers(client)

    response = client.post(
        "/projects",
        json={
            "title": "Test Project",
            "description": "This is a test project"
        },
        headers=headers
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Test Project"
    assert response.json()["status"] == "Planning"


# TEST 2: Check getting all projects
def test_get_all_projects(client):

    headers = get_auth_headers(client)

    # Create a project first
    client.post(
        "/projects",
        json={
            "title": "Project One",
            "description": "First project"
        },
        headers=headers
    )

    response = client.get("/projects", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Project One"


# TEST 3: Check getting a project by ID
def test_get_project_by_id(client):

    headers = get_auth_headers(client)

    create_response = client.post(
        "/projects",
        json={
            "title": "Project Two",
            "description": "Second project"
        },
        headers=headers
    )

    project_id = create_response.json()["id"]

    response = client.get(
        f"/projects/{project_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Project Two"


# TEST 4: Check project update
def test_update_project(client):

    headers = get_auth_headers(client)

    create_response = client.post(
        "/projects",
        json={
            "title": "Old Title",
            "description": "Old Description"
        },
        headers=headers
    )

    project_id = create_response.json()["id"]

    response = client.put(
        f"/projects/{project_id}",
        json={
            "title": "Updated Title",
            "description": "Updated Description",
            "status": "In Progress"
        },
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Title"
    assert response.json()["status"] == "In Progress"


# TEST 5: Check project deletion
def test_delete_project(client):

    headers = get_auth_headers(client)

    create_response = client.post(
        "/projects",
        json={
            "title": "Project To Delete",
            "description": "Delete this project"
        },
        headers=headers
    )

    project_id = create_response.json()["id"]

    response = client.delete(
        f"/projects/{project_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Project deleted successfully!"


# TEST 6: Check getting a project that does not exist
def test_get_project_not_found(client):

    headers = get_auth_headers(client)

    response = client.get("/projects/9999", headers=headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Project not found"


# TEST 7: Check updating a project that does not exist
def test_update_project_not_found(client):

    headers = get_auth_headers(client)

    response = client.put(
        "/projects/9999",
        json={
            "title": "Updated Title"
        },
        headers=headers
    )

    assert response.status_code == 404


# TEST 8: Check deleting a project that does not exist
def test_delete_project_not_found(client):

    headers = get_auth_headers(client)

    response = client.delete("/projects/9999", headers=headers)

    assert response.status_code == 404


# TEST 9: Check project creation without authentication
def test_create_project_without_token(client):

    response = client.post(
        "/projects",
        json={
            "title": "Unauthorized Project",
            "description": "Testing authentication"
        }
    )

    assert response.status_code == 401


# TEST 10: Check that one user cannot access another user's project
def test_user_cannot_access_other_users_project(client):

    # Register and login first user
    first_user_headers = get_auth_headers(client)

    # First user creates a project
    create_response = client.post(
        "/projects",
        json={
            "title": "Private Project",
            "description": "Owned by first user"
        },
        headers=first_user_headers
    )

    project_id = create_response.json()["id"]

    # Register and login second user
    client.post(
        "/register",
        json={
            "name": "Second User",
            "email": "seconduser@example.com",
            "password": "testpassword"
        }
    )

    login_response = client.post(
        "/login",
        data={
            "username": "seconduser@example.com",
            "password": "testpassword"
        }
    )

    second_token = login_response.json()["access_token"]

    second_user_headers = {
        "Authorization": f"Bearer {second_token}"
    }

    # Second user tries to access first user's project
    response = client.get(
        f"/projects/{project_id}",
        headers=second_user_headers
    )

    assert response.status_code == 404
