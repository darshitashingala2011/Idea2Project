
import backend.main as main_module

from conftest import TestingSessionLocal
from unittest.mock import AsyncMock
import base64


# COMMON FUNCTION: Register user and get token
def get_auth_headers(client):

    client.post(
        "/register",
        json={
            "name": "GitHub Test User",
            "email": "githubtest@example.com",
            "password": "testpassword"
        }
    )

    response = client.post(
        "/login",
        data={
            "username": "githubtest@example.com",
            "password": "testpassword"
        }
    )

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


# COMMON FUNCTION: Create fake GitHub account in test database
def create_github_account(client, monkeypatch):

    headers = get_auth_headers(client)

    db = TestingSessionLocal()

    user = db.query(main_module.UserModel).filter(
        main_module.UserModel.email == "githubtest@example.com"
    ).first()

    account = main_module.GitHubAccountModel(
        github_user_id="12345",
        username="testgithub",
        access_token="fake-encrypted-token",
        user_id=user.id
    )

    db.add(account)
    db.commit()
    db.close()

    # Return fake access token
    monkeypatch.setattr(
        main_module,
        "decrypt_github_token",
        lambda token: "fake-github-token"
    )

    return headers


# COMMON CLASS: Fake GitHub API response
class FakeResponse:

    def __init__(self, data):
        self.data = data

    def json(self):
        return self.data

    def raise_for_status(self):
        pass


# =====================================================
# 1. GITHUB PROFILE TESTS
# =====================================================

# TEST 1: Check GitHub profile
def test_get_github_profile_success(client, monkeypatch):

    headers = create_github_account(client, monkeypatch)

    fake_data = {
        "login": "testgithub",
        "name": "Test User",
        "avatar_url": "https://example.com/avatar.png",
        "html_url": "https://github.com/testgithub"
    }

    monkeypatch.setattr(
        main_module.oauth.github,
        "get",
        AsyncMock(return_value=FakeResponse(fake_data))
    )

    response = client.get(
        "/github/profile",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["username"] == "testgithub"


# TEST 2: Check profile without GitHub connection
def test_get_github_profile_without_connection(client):

    headers = get_auth_headers(client)

    response = client.get(
        "/github/profile",
        headers=headers
    )

    assert response.status_code == 404


# TEST 3: Check profile without login token
def test_get_github_profile_without_token(client):

    response = client.get("/github/profile")

    assert response.status_code == 401


# =====================================================
# 2. GITHUB REPOSITORY TESTS
# =====================================================

# TEST 4: Check GitHub repositories
def test_get_repositories_success(client, monkeypatch):

    headers = create_github_account(client, monkeypatch)

    fake_data = [
        {
            "id": 1,
            "name": "Idea2Project",
            "full_name": "testgithub/Idea2Project",
            "private": False,
            "html_url": "https://github.com/testgithub/Idea2Project",
            "default_branch": "main"
        }
    ]

    monkeypatch.setattr(
        main_module.oauth.github,
        "get",
        AsyncMock(return_value=FakeResponse(fake_data))
    )

    response = client.get(
        "/github/repositories",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()[0]["name"] == "Idea2Project"


# TEST 5: Check repositories without GitHub connection
def test_get_repositories_without_connection(client):

    headers = get_auth_headers(client)

    response = client.get(
        "/github/repositories",
        headers=headers
    )

    assert response.status_code == 404


# TEST 6: Check repositories without login
def test_get_repositories_without_token(client):

    response = client.get("/github/repositories")

    assert response.status_code == 401


# =====================================================
# 3. REPOSITORY FILE TREE TESTS
# =====================================================

# TEST 7: Check repository file tree
def test_get_repository_tree_success(client, monkeypatch):

    headers = create_github_account(client, monkeypatch)

    fake_repo = {
        "default_branch": "main"
    }

    fake_tree = {
        "tree": [
            {
                "path": "main.py",
                "type": "blob",
                "size": 100,
                "sha": "abc123"
            },
            {
                "path": "backend",
                "type": "tree",
                "size": 0,
                "sha": "xyz123"
            }
        ],
        "truncated": False
    }

    monkeypatch.setattr(
        main_module.oauth.github,
        "get",
        AsyncMock(side_effect=[
            FakeResponse(fake_repo),
            FakeResponse(fake_tree)
        ])
    )

    response = client.get(
        "/github/repositories/testgithub/Idea2Project/tree",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["total_files"] == 1
    assert response.json()["files"][0]["path"] == "main.py"


# TEST 8: Check tree without GitHub connection
def test_get_repository_tree_without_connection(client):

    headers = get_auth_headers(client)

    response = client.get(
        "/github/repositories/testgithub/Idea2Project/tree",
        headers=headers
    )

    assert response.status_code == 404


# TEST 9: Check tree without login
def test_get_repository_tree_without_token(client):

    response = client.get(
        "/github/repositories/testgithub/Idea2Project/tree"
    )

    assert response.status_code == 401


# =====================================================
# 4. REPOSITORY FILE CONTENT TESTS
# =====================================================

# TEST 10: Check repository file content
def test_get_repository_file_success(client, monkeypatch):

    headers = create_github_account(client, monkeypatch)

    file_content = "print('Hello World')"

    encoded_content = base64.b64encode(
        file_content.encode("utf-8")
    ).decode("utf-8")

    fake_data = {
        "type": "file",
        "content": encoded_content
    }

    monkeypatch.setattr(
        main_module.oauth.github,
        "get",
        AsyncMock(return_value=FakeResponse(fake_data))
    )

    response = client.get(
        "/github/repositories/testgithub/Idea2Project/file",
        params={"path": "main.py"},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["content"] == file_content


# TEST 11: Check selected path is not a file
def test_get_repository_file_not_a_file(client, monkeypatch):

    headers = create_github_account(client, monkeypatch)

    fake_data = {
        "type": "dir"
    }

    monkeypatch.setattr(
        main_module.oauth.github,
        "get",
        AsyncMock(return_value=FakeResponse(fake_data))
    )

    response = client.get(
        "/github/repositories/testgithub/Idea2Project/file",
        params={"path": "backend"},
        headers=headers
    )

    assert response.status_code == 400


# TEST 12: Check file without GitHub connection
def test_get_repository_file_without_connection(client):

    headers = get_auth_headers(client)

    response = client.get(
        "/github/repositories/testgithub/Idea2Project/file",
        params={"path": "main.py"},
        headers=headers
    )

    assert response.status_code == 404


# TEST 13: Check file without login
def test_get_repository_file_without_token(client):

    response = client.get(
        "/github/repositories/testgithub/Idea2Project/file",
        params={"path": "main.py"}
    )

    assert response.status_code == 401


# =====================================================
# 5. AI CODE REVIEW TESTS
# =====================================================

# TEST 14: Check successful repository code review
def test_code_review_success(client, monkeypatch):

    headers = create_github_account(client, monkeypatch)

    fake_repo = {
        "default_branch": "main"
    }

    fake_tree = {
        "tree": [
            {
                "path": "main.py",
                "type": "blob",
                "size": 100,
                "sha": "abc123"
            }
        ],
        "truncated": False
    }

    file_content = "print('Hello World')"

    encoded_content = base64.b64encode(
        file_content.encode("utf-8")
    ).decode("utf-8")

    fake_file = {
        "encoding": "base64",
        "content": encoded_content
    }

    monkeypatch.setattr(
        main_module.oauth.github,
        "get",
        AsyncMock(side_effect=[
            FakeResponse(fake_repo),
            FakeResponse(fake_tree),
            FakeResponse(fake_file)
        ])
    )

    # Give fake AI review report
    monkeypatch.setattr(
        main_module,
        "review_repository_code",
        lambda repository_name, files: {
            "total_batches": 1,
            "successful_batches": 1,
            "failed_batches": [],
            "consolidated_report": "Sample code review report"
        }
    )

    response = client.post(
        "/github/repositories/testgithub/Idea2Project/review",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["saved_to_database"] is True
    assert response.json()["reviewed_files"] == 1


# TEST 15: Check AI review failure
def test_code_review_failure(client, monkeypatch):

    headers = create_github_account(client, monkeypatch)

    fake_repo = {
        "default_branch": "main"
    }

    fake_tree = {
        "tree": [
            {
                "path": "main.py",
                "type": "blob",
                "size": 100,
                "sha": "abc123"
            }
        ],
        "truncated": False
    }

    file_content = "print('Hello World')"

    encoded_content = base64.b64encode(
        file_content.encode("utf-8")
    ).decode("utf-8")

    fake_file = {
        "encoding": "base64",
        "content": encoded_content
    }

    monkeypatch.setattr(
        main_module.oauth.github,
        "get",
        AsyncMock(side_effect=[
            FakeResponse(fake_repo),
            FakeResponse(fake_tree),
            FakeResponse(fake_file)
        ])
    )

    # Return empty AI report
    monkeypatch.setattr(
        main_module,
        "review_repository_code",
        lambda repository_name, files: {
            "consolidated_report": None
        }
    )

    response = client.post(
        "/github/repositories/testgithub/Idea2Project/review",
        headers=headers
    )

    assert response.status_code == 502


# TEST 16: Check code review without GitHub connection
def test_code_review_without_connection(client):

    headers = get_auth_headers(client)

    response = client.post(
        "/github/repositories/testgithub/Idea2Project/review",
        headers=headers
    )

    assert response.status_code == 404


# TEST 17: Check code review without login
def test_code_review_without_token(client):

    response = client.post(
        "/github/repositories/testgithub/Idea2Project/review"
    )

    assert response.status_code == 401


# TEST 18: Check code review when no supported files exist
def test_code_review_no_supported_files(client, monkeypatch):

    headers = create_github_account(client, monkeypatch)

    fake_repo = {
        "default_branch": "main"
    }

    fake_tree = {
        "tree": [
            {
                "path": "image.png",
                "type": "blob",
                "size": 100,
                "sha": "abc123"
            }
        ],
        "truncated": False
    }

    monkeypatch.setattr(
        main_module.oauth.github,
        "get",
        AsyncMock(side_effect=[
            FakeResponse(fake_repo),
            FakeResponse(fake_tree)
        ])
    )

    response = client.post(
        "/github/repositories/testgithub/Idea2Project/review",
        headers=headers
    )

    assert response.status_code == 400


# =====================================================
# 6. CODE REVIEW HISTORY TESTS
# =====================================================

# TEST 19: Check all saved code reviews
def test_get_all_code_reviews(client):

    headers = get_auth_headers(client)

    response = client.get(
        "/github/reviews",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["total_reviews"] == 0


# TEST 20: Check code review without login
def test_get_code_reviews_without_token(client):

    response = client.get("/github/reviews")

    assert response.status_code == 401


# TEST 21: Check non-existing code review
def test_get_non_existing_code_review(client):

    headers = get_auth_headers(client)

    response = client.get(
        "/github/reviews/99999",
        headers=headers
    )

    assert response.status_code == 404


# TEST 22: Check deleting non-existing code review
def test_delete_non_existing_code_review(client):

    headers = get_auth_headers(client)

    response = client.delete(
        "/github/reviews/99999",
        headers=headers
    )

    assert response.status_code == 404


# =====================================================
# 7. GITHUB DISCONNECT TESTS
# =====================================================

# TEST 23: Check GitHub account disconnect
def test_github_disconnect_success(client, monkeypatch):

    headers = create_github_account(client, monkeypatch)

    response = client.delete(
        "/github/disconnect",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["message"] == (
        "GitHub account disconnected successfully"
    )


# TEST 24: Check disconnect without GitHub connection
def test_github_disconnect_without_connection(client):

    headers = get_auth_headers(client)

    response = client.delete(
        "/github/disconnect",
        headers=headers
    )

    assert response.status_code == 404


# TEST 25: Check disconnect without login
def test_github_disconnect_without_token(client):

    response = client.delete("/github/disconnect")

    assert response.status_code == 401


# =====================================================
# 8. CODE REVIEW DELETE TESTS
# =====================================================

# TEST 26: Check deleting saved code review
def test_delete_code_review(client, monkeypatch):

    headers = create_github_account(client, monkeypatch)

    # Create fake saved review
    db = TestingSessionLocal()

    user = db.query(main_module.UserModel).filter(
        main_module.UserModel.email == "githubtest@example.com"
    ).first()

    review = main_module.CodeReviewModel(
        repository_name="testgithub/Idea2Project",
        total_files=1,
        total_batches=1,
        successful_batches=1,
        report="Sample review report",
        user_id=user.id
    )

    db.add(review)
    db.commit()
    db.refresh(review)

    review_id = review.id
    db.close()

    response = client.delete(
        f"/github/reviews/{review_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["review_id"] == review_id


# TEST 27: Check deleting code review without login
def test_delete_code_review_without_token(client):

    response = client.delete("/github/reviews/1")

    assert response.status_code == 401
