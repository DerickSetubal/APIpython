import pytest

from app import Task, create_app, db


@pytest.fixture
def client(tmp_path):
    app = create_app(f"sqlite:///{tmp_path / 'test.db'}")
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client
    with app.app_context():
        db.session.remove()
        db.drop_all()


def test_task_crud(client):
    response = client.post(
        "/tasks",
        json={"titulo": "Estudar Flask", "descricao": "Criar API", "concluida": False},
    )
    assert response.status_code == 201
    task = response.get_json()
    assert task["id"] == 1

    response = client.get("/tasks")
    assert response.status_code == 200
    assert len(response.get_json()) == 1

    response = client.put("/tasks/1", json={"concluida": True})
    assert response.status_code == 200
    assert response.get_json()["concluida"] is True

    response = client.delete("/tasks/1")
    assert response.status_code == 200
    assert client.get("/tasks/1").status_code == 404


def test_title_is_required(client):
    response = client.post("/tasks", json={"descricao": "Sem titulo"})

    assert response.status_code == 400
    assert "titulo" in response.get_json()["erro"]
