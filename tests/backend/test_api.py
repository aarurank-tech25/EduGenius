def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"


def test_register_and_login_flow(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "newstudent@edugenius.ai",
            "full_name": "New Student",
            "password": "Password123!",
            "role": "student",
        },
    )
    assert reg.status_code == 201
    assert reg.json()["email"] == "newstudent@edugenius.ai"

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "newstudent@edugenius.ai", "password": "Password123!"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["full_name"] == "New Student"


def test_student_learning_journey(client):
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "student@edugenius.ai", "password": "Student@1234"},
    )
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    # 1. List courses & enroll
    courses = client.get("/api/v1/courses").json()
    assert len(courses) >= 1
    course_id = courses[0]["id"]
    enroll = client.post(f"/api/v1/courses/{course_id}/enroll", headers=headers)
    assert enroll.status_code == 201

    # 2. Take assessment
    assessments = client.get("/api/v1/assessments").json()
    assert len(assessments) >= 1
    first_assessment = assessments[0]
    answers = [{"question_id": q["id"], "selected_option": "A"} for q in first_assessment["questions"]]
    submit = client.post(
        f"/api/v1/assessments/{first_assessment['id']}/submit",
        json={"answers": answers},
        headers=headers,
    )
    assert submit.status_code == 200
    assert "score_percent" in submit.json()

    # 3. Generate learning path & recommendations
    path = client.post("/api/v1/learning/path/generate", headers=headers)
    assert path.status_code == 200
    assert len(path.json()["items"]) >= 1

    recs = client.get("/api/v1/learning/recommendations", headers=headers)
    assert recs.status_code == 200

    # 4. AI Doubt Assistant (local fallback)
    chat = client.post(
        "/api/v1/assistant/chat",
        json={"message": "What is a Python dictionary?", "topic": "Python"},
        headers=headers,
    )
    assert chat.status_code == 200
    assert len(chat.json()["messages"]) == 2
