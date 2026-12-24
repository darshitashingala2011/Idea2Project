
import backend.main as main_module


# COMMON FUNCTION: Register user and get login token
def get_auth_headers(client):

    client.post(
        "/register",
        json={
            "name": "Test User",
            "email": "aitest@example.com",
            "password": "testpassword"
        }
    )

    response = client.post(
        "/login",
        data={
            "username": "aitest@example.com",
            "password": "testpassword"
        }
    )

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


# =====================================================
# 1. AI IDEA ANALYSIS TESTS
# =====================================================

# TEST 1: Check successful idea analysis
def test_analyze_idea_success(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "analyze_idea",
        lambda idea: "Sample AI analysis"
    )

    response = client.post(
        "/ai/analyze",
        json={"idea": "AI education platform"},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["analysis"] == "Sample AI analysis"
    assert response.json()["analysis_id"] is not None


# TEST 2: Check AI analysis failure
def test_analyze_idea_failure(client, monkeypatch):

    headers = get_auth_headers(client)

    def fake_error(idea):
        raise Exception("Gemini error")

    monkeypatch.setattr(
        main_module,
        "analyze_idea",
        fake_error
    )

    response = client.post(
        "/ai/analyze",
        json={"idea": "AI education platform"},
        headers=headers
    )

    assert response.status_code == 503


# TEST 3: Check analysis without login
def test_analyze_idea_without_token(client):

    response = client.post(
        "/ai/analyze",
        json={"idea": "AI education platform"}
    )

    assert response.status_code == 401


# TEST 4: Check all saved analyses
def test_get_all_analyses(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "analyze_idea",
        lambda idea: "Sample analysis"
    )

    client.post(
        "/ai/analyze",
        json={"idea": "AI project"},
        headers=headers
    )

    response = client.get(
        "/ai/analyses",
        headers=headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


# TEST 5: Check analysis by ID
def test_get_analysis_by_id(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "analyze_idea",
        lambda idea: "Sample analysis"
    )

    create_response = client.post(
        "/ai/analyze",
        json={"idea": "AI project"},
        headers=headers
    )

    analysis_id = create_response.json()["analysis_id"]

    response = client.get(
        f"/ai/analyses/{analysis_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["idea"] == "AI project"


# TEST 6: Check analysis update
def test_update_analysis(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "analyze_idea",
        lambda idea: "Sample analysis"
    )

    create_response = client.post(
        "/ai/analyze",
        json={"idea": "AI project"},
        headers=headers
    )

    analysis_id = create_response.json()["analysis_id"]

    response = client.patch(
        f"/ai/analyses/{analysis_id}",
        json={"analysis": "Updated analysis"},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["analysis"]["analysis"] == "Updated analysis"


# TEST 7: Check analysis deletion
def test_delete_analysis(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "analyze_idea",
        lambda idea: "Sample analysis"
    )

    create_response = client.post(
        "/ai/analyze",
        json={"idea": "AI project"},
        headers=headers
    )

    analysis_id = create_response.json()["analysis_id"]

    response = client.delete(
        f"/ai/analyses/{analysis_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Analysis deleted successfully"


# TEST 8: Check non-existing analysis
def test_get_non_existing_analysis(client):

    headers = get_auth_headers(client)

    response = client.get(
        "/ai/analyses/99999",
        headers=headers
    )

    assert response.status_code == 404


# =====================================================
# 2. AI CHATBOT TESTS
# =====================================================

# TEST 9: Check successful chatbot response
def test_ai_chat_success(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "chat_with_ai",
        lambda question, history: "Sample AI answer"
    )

    response = client.post(
        "/ai/chat",
        json={"question": "What is Python?"},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["answer"] == "Sample AI answer"
    assert response.json()["chat_id"] is not None


# TEST 10: Check chatbot failure
def test_ai_chat_failure(client, monkeypatch):

    headers = get_auth_headers(client)

    def fake_error(question, history):
        raise Exception("Gemini error")

    monkeypatch.setattr(
        main_module,
        "chat_with_ai",
        fake_error
    )

    response = client.post(
        "/ai/chat",
        json={"question": "Explain Python"},
        headers=headers
    )

    assert response.status_code == 503


# TEST 11: Check chatbot without login
def test_ai_chat_without_token(client):

    response = client.post(
        "/ai/chat",
        json={"question": "Explain Python"}
    )

    assert response.status_code == 401


# TEST 12: Check chatbot history
def test_get_chat_history(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "chat_with_ai",
        lambda question, history: "Sample answer"
    )

    client.post(
        "/ai/chat",
        json={"question": "Question 1"},
        headers=headers
    )

    response = client.get(
        "/ai/chats",
        headers=headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


# TEST 13: Check chat by ID
def test_get_chat_by_id(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "chat_with_ai",
        lambda question, history: "Sample answer"
    )

    create_response = client.post(
        "/ai/chat",
        json={"question": "What is Python?"},
        headers=headers
    )

    chat_id = create_response.json()["chat_id"]

    response = client.get(
        f"/ai/chats/{chat_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["question"] == "What is Python?"


# TEST 14: Check non-existing chat
def test_get_non_existing_chat(client):

    headers = get_auth_headers(client)

    response = client.get(
        "/ai/chats/99999",
        headers=headers
    )

    assert response.status_code == 404


# TEST 15: Check chat deletion
def test_delete_chat(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "chat_with_ai",
        lambda question, history: "Sample answer"
    )

    create_response = client.post(
        "/ai/chat",
        json={"question": "Hello"},
        headers=headers
    )

    chat_id = create_response.json()["chat_id"]

    response = client.delete(
        f"/ai/chats/{chat_id}",
        headers=headers
    )

    assert response.status_code == 200


# TEST 16: Check clearing complete chat history
def test_clear_chat_history(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "chat_with_ai",
        lambda question, history: "Sample answer"
    )

    client.post(
        "/ai/chat",
        json={"question": "Question 1"},
        headers=headers
    )

    client.post(
        "/ai/chat",
        json={"question": "Question 2"},
        headers=headers
    )

    response = client.delete(
        "/ai/chats",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["deleted_chats"] == 2


# =====================================================
# 3. SRS GENERATION TESTS
# =====================================================

# TEST 17: Check successful SRS generation
def test_generate_srs_success(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_srs",
        lambda idea: "Sample SRS document"
    )

    response = client.post(
        "/ai/generate-srs",
        json={"idea": "Student management system"},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["srs_content"] == "Sample SRS document"


# TEST 18: Check SRS generation failure
def test_generate_srs_failure(client, monkeypatch):

    headers = get_auth_headers(client)

    def fake_error(idea):
        raise Exception("Gemini error")

    monkeypatch.setattr(main_module, "generate_srs", fake_error)

    response = client.post(
        "/ai/generate-srs",
        json={"idea": "Student management system"},
        headers=headers
    )

    assert response.status_code == 503


# TEST 19: Check all saved SRS documents
def test_get_all_srs(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_srs",
        lambda idea: "Sample SRS"
    )

    client.post(
        "/ai/generate-srs",
        json={"idea": "Student management system"},
        headers=headers
    )

    response = client.get("/ai/srs", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1


# TEST 20: Check SRS by ID
def test_get_srs_by_id(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_srs",
        lambda idea: "Sample SRS"
    )

    create_response = client.post(
        "/ai/generate-srs",
        json={"idea": "Student management system"},
        headers=headers
    )

    srs_id = create_response.json()["srs_id"]

    response = client.get(
        f"/ai/srs/{srs_id}",
        headers=headers
    )

    assert response.status_code == 200


# TEST 21: Check SRS update
def test_update_srs(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_srs",
        lambda idea: "Sample SRS"
    )

    create_response = client.post(
        "/ai/generate-srs",
        json={"idea": "Student management system"},
        headers=headers
    )

    srs_id = create_response.json()["srs_id"]

    response = client.patch(
        f"/ai/srs/{srs_id}",
        json={"srs_content": "Updated SRS"},
        headers=headers
    )

    assert response.status_code == 200


# TEST 22: Check SRS deletion
def test_delete_srs(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_srs",
        lambda idea: "Sample SRS"
    )

    create_response = client.post(
        "/ai/generate-srs",
        json={"idea": "Student management system"},
        headers=headers
    )

    srs_id = create_response.json()["srs_id"]

    response = client.delete(
        f"/ai/srs/{srs_id}",
        headers=headers
    )

    assert response.status_code == 200


# TEST 23: Check deletion of all SRS documents
def test_delete_all_srs(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_srs",
        lambda idea: "Sample SRS"
    )

    client.post(
        "/ai/generate-srs",
        json={"idea": "Project 1"},
        headers=headers
    )

    response = client.delete("/ai/srs", headers=headers)

    assert response.status_code == 200
    assert response.json()["deleted_count"] == 1


# TEST 24: Check non-existing SRS
def test_get_non_existing_srs(client):

    headers = get_auth_headers(client)

    response = client.get("/ai/srs/99999", headers=headers)

    assert response.status_code == 404


# =====================================================
# 4. TECH STACK TESTS
# =====================================================

# TEST 25: Check successful tech stack recommendation
def test_tech_stack_success(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "recommend_tech_stack",
        lambda idea: "React, FastAPI and PostgreSQL"
    )

    response = client.post(
        "/ai/recommend-tech-stack",
        json={"idea": "AI education platform"},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["recommendations"] == (
        "React, FastAPI and PostgreSQL"
    )


# TEST 26: Check tech stack generation failure
def test_tech_stack_failure(client, monkeypatch):

    headers = get_auth_headers(client)

    def fake_error(idea):
        raise Exception("Gemini error")

    monkeypatch.setattr(
        main_module,
        "recommend_tech_stack",
        fake_error
    )

    response = client.post(
        "/ai/recommend-tech-stack",
        json={"idea": "AI education platform"},
        headers=headers
    )

    assert response.status_code == 503


# TEST 27: Check all saved tech stacks
def test_get_all_tech_stacks(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "recommend_tech_stack",
        lambda idea: "React and FastAPI"
    )

    client.post(
        "/ai/recommend-tech-stack",
        json={"idea": "AI project"},
        headers=headers
    )

    response = client.get("/ai/tech-stacks", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1


# TEST 28: Check tech stack by ID
def test_get_tech_stack_by_id(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "recommend_tech_stack",
        lambda idea: "React and FastAPI"
    )

    create_response = client.post(
        "/ai/recommend-tech-stack",
        json={"idea": "AI project"},
        headers=headers
    )

    stack_id = create_response.json()["stack_id"]

    response = client.get(
        f"/ai/tech-stacks/{stack_id}",
        headers=headers
    )

    assert response.status_code == 200


# TEST 29: Check tech stack update
def test_update_tech_stack(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "recommend_tech_stack",
        lambda idea: "React and FastAPI"
    )

    create_response = client.post(
        "/ai/recommend-tech-stack",
        json={"idea": "AI project"},
        headers=headers
    )

    stack_id = create_response.json()["stack_id"]

    response = client.patch(
        f"/ai/tech-stacks/{stack_id}",
        json={"recommendations": "Updated technologies"},
        headers=headers
    )

    assert response.status_code == 200


# TEST 30: Check tech stack deletion
def test_delete_tech_stack(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "recommend_tech_stack",
        lambda idea: "React and FastAPI"
    )

    create_response = client.post(
        "/ai/recommend-tech-stack",
        json={"idea": "AI project"},
        headers=headers
    )

    stack_id = create_response.json()["stack_id"]

    response = client.delete(
        f"/ai/tech-stacks/{stack_id}",
        headers=headers
    )

    assert response.status_code == 200


# TEST 31: Check deletion of all tech stacks
def test_delete_all_tech_stacks(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "recommend_tech_stack",
        lambda idea: "React and FastAPI"
    )

    client.post(
        "/ai/recommend-tech-stack",
        json={"idea": "AI project"},
        headers=headers
    )

    response = client.delete(
        "/ai/tech-stacks",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["deleted_count"] == 1


# TEST 32: Check non-existing tech stack
def test_get_non_existing_tech_stack(client):

    headers = get_auth_headers(client)

    response = client.get(
        "/ai/tech-stacks/99999",
        headers=headers
    )

    assert response.status_code == 404


# =====================================================
# 5. ROADMAP TESTS
# =====================================================

# TEST 33: Check successful roadmap generation
def test_generate_roadmap_success(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_roadmap",
        lambda idea: "Phase 1, Phase 2 and Phase 3"
    )

    response = client.post(
        "/ai/generate-roadmap",
        json={"idea": "AI project"},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["roadmap"] == "Phase 1, Phase 2 and Phase 3"


# TEST 34: Check roadmap generation failure
def test_generate_roadmap_failure(client, monkeypatch):

    headers = get_auth_headers(client)

    def fake_error(idea):
        raise Exception("Gemini error")

    monkeypatch.setattr(
        main_module,
        "generate_roadmap",
        fake_error
    )

    response = client.post(
        "/ai/generate-roadmap",
        json={"idea": "AI project"},
        headers=headers
    )

    assert response.status_code == 503


# TEST 35: Check all saved roadmaps
def test_get_all_roadmaps(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_roadmap",
        lambda idea: "Sample roadmap"
    )

    client.post(
        "/ai/generate-roadmap",
        json={"idea": "AI project"},
        headers=headers
    )

    response = client.get("/ai/roadmaps", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1


# TEST 36: Check roadmap by ID
def test_get_roadmap_by_id(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_roadmap",
        lambda idea: "Sample roadmap"
    )

    create_response = client.post(
        "/ai/generate-roadmap",
        json={"idea": "AI project"},
        headers=headers
    )

    roadmap_id = create_response.json()["roadmap_id"]

    response = client.get(
        f"/ai/roadmaps/{roadmap_id}",
        headers=headers
    )

    assert response.status_code == 200


# TEST 37: Check roadmap update
def test_update_roadmap(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_roadmap",
        lambda idea: "Sample roadmap"
    )

    create_response = client.post(
        "/ai/generate-roadmap",
        json={"idea": "AI project"},
        headers=headers
    )

    roadmap_id = create_response.json()["roadmap_id"]

    response = client.patch(
        f"/ai/roadmaps/{roadmap_id}",
        json={"roadmap": "Updated roadmap"},
        headers=headers
    )

    assert response.status_code == 200


# TEST 38: Check roadmap deletion
def test_delete_roadmap(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_roadmap",
        lambda idea: "Sample roadmap"
    )

    create_response = client.post(
        "/ai/generate-roadmap",
        json={"idea": "AI project"},
        headers=headers
    )

    roadmap_id = create_response.json()["roadmap_id"]

    response = client.delete(
        f"/ai/roadmaps/{roadmap_id}",
        headers=headers
    )

    assert response.status_code == 200


# TEST 39: Check deletion of all roadmaps
def test_delete_all_roadmaps(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_roadmap",
        lambda idea: "Sample roadmap"
    )

    client.post(
        "/ai/generate-roadmap",
        json={"idea": "AI project"},
        headers=headers
    )

    response = client.delete("/ai/roadmaps", headers=headers)

    assert response.status_code == 200
    assert response.json()["deleted_count"] == 1


# TEST 40: Check non-existing roadmap
def test_get_non_existing_roadmap(client):

    headers = get_auth_headers(client)

    response = client.get(
        "/ai/roadmaps/99999",
        headers=headers
    )

    assert response.status_code == 404


# =====================================================
# 6. SYSTEM ARCHITECTURE TESTS
# =====================================================

# TEST 41: Check successful architecture generation
def test_generate_architecture_success(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_architecture",
        lambda idea: "Frontend, Backend and Database"
    )

    response = client.post(
        "/ai/generate-architecture",
        json={"idea": "AI project"},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["architecture"] == (
        "Frontend, Backend and Database"
    )


# TEST 42: Check architecture generation failure
def test_generate_architecture_failure(client, monkeypatch):

    headers = get_auth_headers(client)

    def fake_error(idea):
        raise Exception("Gemini error")

    monkeypatch.setattr(
        main_module,
        "generate_architecture",
        fake_error
    )

    response = client.post(
        "/ai/generate-architecture",
        json={"idea": "AI project"},
        headers=headers
    )

    assert response.status_code == 503


# TEST 43: Check all saved architectures
def test_get_all_architectures(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_architecture",
        lambda idea: "Sample architecture"
    )

    client.post(
        "/ai/generate-architecture",
        json={"idea": "AI project"},
        headers=headers
    )

    response = client.get("/ai/architectures", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1


# TEST 44: Check architecture by ID
def test_get_architecture_by_id(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_architecture",
        lambda idea: "Sample architecture"
    )

    create_response = client.post(
        "/ai/generate-architecture",
        json={"idea": "AI project"},
        headers=headers
    )

    architecture_id = create_response.json()["architecture_id"]

    response = client.get(
        f"/ai/architectures/{architecture_id}",
        headers=headers
    )

    assert response.status_code == 200


# TEST 45: Check architecture update
def test_update_architecture(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_architecture",
        lambda idea: "Sample architecture"
    )

    create_response = client.post(
        "/ai/generate-architecture",
        json={"idea": "AI project"},
        headers=headers
    )

    architecture_id = create_response.json()["architecture_id"]

    response = client.patch(
        f"/ai/architectures/{architecture_id}",
        json={"architecture": "Updated architecture"},
        headers=headers
    )

    assert response.status_code == 200


# TEST 46: Check architecture deletion
def test_delete_architecture(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_architecture",
        lambda idea: "Sample architecture"
    )

    create_response = client.post(
        "/ai/generate-architecture",
        json={"idea": "AI project"},
        headers=headers
    )

    architecture_id = create_response.json()["architecture_id"]

    response = client.delete(
        f"/ai/architectures/{architecture_id}",
        headers=headers
    )

    assert response.status_code == 200


# TEST 47: Check deletion of all architectures
def test_delete_all_architectures(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_architecture",
        lambda idea: "Sample architecture"
    )

    client.post(
        "/ai/generate-architecture",
        json={"idea": "AI project"},
        headers=headers
    )

    response = client.delete(
        "/ai/architectures",
        headers=headers
    )

    assert response.status_code == 200


# TEST 48: Check non-existing architecture
def test_get_non_existing_architecture(client):

    headers = get_auth_headers(client)

    response = client.get(
        "/ai/architectures/99999",
        headers=headers
    )

    assert response.status_code == 404


# =====================================================
# 7. DATABASE SCHEMA TESTS
# =====================================================

# TEST 49: Check successful database schema generation
def test_generate_database_schema_success(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_database_schema",
        lambda idea: "CREATE TABLE students (...)"
    )

    response = client.post(
        "/ai/generate-database-schema",
        json={"idea": "Student management system"},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["schema_content"] == (
        "CREATE TABLE students (...)"
    )


# TEST 50: Check database schema generation failure
def test_generate_database_schema_failure(client, monkeypatch):

    headers = get_auth_headers(client)

    def fake_error(idea):
        raise Exception("Gemini error")

    monkeypatch.setattr(
        main_module,
        "generate_database_schema",
        fake_error
    )

    response = client.post(
        "/ai/generate-database-schema",
        json={"idea": "Student management system"},
        headers=headers
    )

    assert response.status_code == 503


# TEST 51: Check all saved database schemas
def test_get_all_database_schemas(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_database_schema",
        lambda idea: "Sample database schema"
    )

    client.post(
        "/ai/generate-database-schema",
        json={"idea": "Student management system"},
        headers=headers
    )

    response = client.get(
        "/ai/database-schemas",
        headers=headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


# TEST 52: Check database schema by ID
def test_get_database_schema_by_id(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_database_schema",
        lambda idea: "Sample schema"
    )

    create_response = client.post(
        "/ai/generate-database-schema",
        json={"idea": "Student management system"},
        headers=headers
    )

    schema_id = create_response.json()["schema_id"]

    response = client.get(
        f"/ai/database-schemas/{schema_id}",
        headers=headers
    )

    assert response.status_code == 200


# TEST 53: Check database schema update
def test_update_database_schema(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_database_schema",
        lambda idea: "Sample schema"
    )

    create_response = client.post(
        "/ai/generate-database-schema",
        json={"idea": "Student management system"},
        headers=headers
    )

    schema_id = create_response.json()["schema_id"]

    response = client.patch(
        f"/ai/database-schemas/{schema_id}",
        json={"schema_content": "Updated schema"},
        headers=headers
    )

    assert response.status_code == 200


# TEST 54: Check database schema deletion
def test_delete_database_schema(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_database_schema",
        lambda idea: "Sample schema"
    )

    create_response = client.post(
        "/ai/generate-database-schema",
        json={"idea": "Student management system"},
        headers=headers
    )

    schema_id = create_response.json()["schema_id"]

    response = client.delete(
        f"/ai/database-schemas/{schema_id}",
        headers=headers
    )

    assert response.status_code == 200


# TEST 55: Check deletion of all database schemas
def test_delete_all_database_schemas(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_database_schema",
        lambda idea: "Sample schema"
    )

    client.post(
        "/ai/generate-database-schema",
        json={"idea": "Student management system"},
        headers=headers
    )

    response = client.delete(
        "/ai/database-schemas",
        headers=headers
    )

    assert response.status_code == 200


# TEST 56: Check non-existing database schema
def test_get_non_existing_database_schema(client):

    headers = get_auth_headers(client)

    response = client.get(
        "/ai/database-schemas/99999",
        headers=headers
    )

    assert response.status_code == 404


# =====================================================
# 8. API DESIGN TESTS
# =====================================================

# TEST 57: Check successful API design generation
def test_generate_api_design_success(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_api_design",
        lambda idea: "GET /students and POST /students"
    )

    response = client.post(
        "/ai/generate-api-design",
        json={"idea": "Student management system"},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["api_design"] == (
        "GET /students and POST /students"
    )


# TEST 58: Check API design generation failure
def test_generate_api_design_failure(client, monkeypatch):

    headers = get_auth_headers(client)

    def fake_error(idea):
        raise Exception("Gemini error")

    monkeypatch.setattr(
        main_module,
        "generate_api_design",
        fake_error
    )

    response = client.post(
        "/ai/generate-api-design",
        json={"idea": "Student management system"},
        headers=headers
    )

    assert response.status_code == 503


# TEST 59: Check all saved API designs
def test_get_all_api_designs(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_api_design",
        lambda idea: "Sample API design"
    )

    client.post(
        "/ai/generate-api-design",
        json={"idea": "Student management system"},
        headers=headers
    )

    response = client.get(
        "/ai/api-designs",
        headers=headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


# TEST 60: Check API design by ID
def test_get_api_design_by_id(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_api_design",
        lambda idea: "Sample API design"
    )

    create_response = client.post(
        "/ai/generate-api-design",
        json={"idea": "Student management system"},
        headers=headers
    )

    design_id = create_response.json()["api_design_id"]

    response = client.get(
        f"/ai/api-designs/{design_id}",
        headers=headers
    )

    assert response.status_code == 200


# TEST 61: Check API design update
def test_update_api_design(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_api_design",
        lambda idea: "Sample API design"
    )

    create_response = client.post(
        "/ai/generate-api-design",
        json={"idea": "Student management system"},
        headers=headers
    )

    design_id = create_response.json()["api_design_id"]

    response = client.patch(
        f"/ai/api-designs/{design_id}",
        json={"api_design": "Updated API design"},
        headers=headers
    )

    assert response.status_code == 200


# TEST 62: Check API design deletion
def test_delete_api_design(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_api_design",
        lambda idea: "Sample API design"
    )

    create_response = client.post(
        "/ai/generate-api-design",
        json={"idea": "Student management system"},
        headers=headers
    )

    design_id = create_response.json()["api_design_id"]

    response = client.delete(
        f"/ai/api-designs/{design_id}",
        headers=headers
    )

    assert response.status_code == 200


# TEST 63: Check deletion of all API designs
def test_delete_all_api_designs(client, monkeypatch):

    headers = get_auth_headers(client)

    monkeypatch.setattr(
        main_module,
        "generate_api_design",
        lambda idea: "Sample API design"
    )

    client.post(
        "/ai/generate-api-design",
        json={"idea": "Student management system"},
        headers=headers
    )

    response = client.delete(
        "/ai/api-designs",
        headers=headers
    )

    assert response.status_code == 200


# TEST 64: Check non-existing API design
def test_get_non_existing_api_design(client):

    headers = get_auth_headers(client)

    response = client.get(
        "/ai/api-designs/99999",
        headers=headers
    )

    assert response.status_code == 404
