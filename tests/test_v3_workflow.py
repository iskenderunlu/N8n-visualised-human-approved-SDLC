from fastapi.testclient import TestClient

from app.main import app
import app.services.orchestrator as orchestrator

client = TestClient(app)


def create():
    return client.post(
        "/api/projects",
        json={
            "title": "Customer Order Tracking Application",
            "description": (
                "Customers must be able to view the current status of their orders "
                "using an order number, and operations staff must be able to update the status."
            ),
            "requester": "Sales",
            "priority": "high",
        },
    )


def test_end_to_end_approval_review_and_sandbox_tests(monkeypatch):
    monkeypatch.setattr(
        orchestrator,
        "sandbox_run",
        lambda files: __import__("asyncio").sleep(
            0, result={"status": "passed", "exit_code": 0, "output": "3 passed"}
        ),
    )
    project = create().json()
    project_id = project["project_id"]
    assert project["status"] == "awaiting_design_approval" and project["files"] == []

    approval = client.post(
        f"/api/projects/{project_id}/approve-design",
        json={"reviewer": "Product Owner", "comment": "Approved"},
    )
    assert approval.status_code == 200
    assert approval.json()["status"] == "design_approved"

    generation = client.post(f"/api/projects/{project_id}/generate-code")
    assert generation.status_code == 200
    assert generation.json()["status"] == "code_generated"

    review = client.post(f"/api/projects/{project_id}/review")
    assert review.status_code == 200
    assert review.json()["review"]["status"] == "passed"

    tests = client.post(f"/api/projects/{project_id}/run-tests")
    assert tests.status_code == 200
    assert tests.json()["test_result"]["status"] == "passed"

    release = client.post(
        f"/api/projects/{project_id}/approve-release",
        json={"reviewer": "Release Manager", "comment": "Approved"},
    )
    assert release.status_code == 200
    assert release.json()["status"] == "ready_for_manual_release"


def test_cannot_generate_before_design_approval():
    project_id = create().json()["project_id"]
    assert client.post(f"/api/projects/{project_id}/generate-code").status_code == 409


def test_reject_design_prevents_code_generation():
    project_id = create().json()["project_id"]
    response = client.post(
        f"/api/projects/{project_id}/reject-design",
        json={"reviewer": "Product Owner", "reason": "Requirements need clarification"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "rejected"
    assert client.post(f"/api/projects/{project_id}/generate-code").status_code == 409


def test_release_requires_both_gates():
    project_id = create().json()["project_id"]
    response = client.post(
        f"/api/projects/{project_id}/approve-release",
        json={"reviewer": "Release Manager"},
    )
    assert response.status_code == 409


def test_generated_file_path_validation():
    from app.agents.developer_agent import validate_files
    import pytest

    with pytest.raises(ValueError):
        validate_files(
            {
                "files": [
                    {"path": "../escape.py", "content": "x"},
                    {"path": "tests/test_x.py", "content": ""},
                ]
            }
        )
