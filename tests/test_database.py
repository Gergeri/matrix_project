import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.api import app
from src.database import Base, get_db
from src.models import Matrix, MatrixElement, Operation


@pytest.fixture
def client(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False},
    )

    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)

    def override_get_db():
        with session() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    engine.dispose()


DATA = {
    "matrix": [
        [5, 2, 8],
        [1, 4, 6],
        [9, 3, 7],
    ]
}


def test_create_operation(client):
    response = client.post("/operations", json=DATA)
    assert response.status_code == 201


def test_matrix_result(client):
    response = client.post("/operations", json=DATA)
    assert response.json()["result"] == [
        [5, 2, 8],
        [9, 3, 7],
        [1, 4, 6],
    ]


def test_get_operations(client):
    client.post("/operations", json=DATA)
    response = client.get("/operations")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_operation(client):
    created = client.post("/operations", json=DATA).json()
    response = client.get(f"/operations/{created['id']}")
    assert response.status_code == 200
    assert response.json()["source"] == DATA["matrix"]


def test_update_operation(client):
    created = client.post("/operations", json=DATA).json()
    new_data = {"matrix": [[1, 2], [3, 4]]}

    response = client.put(
        f"/operations/{created['id']}",
        json=new_data,
    )

    assert response.status_code == 200
    assert response.json()["source"] == new_data["matrix"]
    assert response.json()["result"] == [[3, 4], [1, 2]]


def test_delete_operation(client):
    created = client.post("/operations", json=DATA).json()
    url = f"/operations/{created['id']}"

    assert client.delete(url).status_code == 200
    assert client.get(url).status_code == 404


def test_empty_matrix(client):
    response = client.post(
        "/operations", json={"matrix": []}
    )
    assert response.status_code == 422


def test_invalid_matrix(client):
    response = client.post(
        "/operations",
        json={"matrix": [[1, 2], [3]]},
    )
    assert response.status_code == 422


def test_missing_operation(client):
    response = client.get("/operations/999")
    assert response.status_code == 404


def test_database_records(client):
    client.post("/operations", json=DATA)

    override = app.dependency_overrides[get_db]
    generator = override()

    try:
        db = next(generator)

        assert db.query(Matrix).count() == 2
        assert db.query(MatrixElement).count() == 18
        assert db.query(Operation).count() == 1
    finally:
        generator.close()


def test_web_interface(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Перестановка строк матрицы" in response.text


def test_statistics_empty(client):
    response = client.get("/statistics")
    assert response.status_code == 200
    assert response.json()["operations"] == 0
    assert response.json()["mean"] is None


def test_statistics_data(client):
    client.post("/operations", json=DATA)
    response = client.get("/statistics")
    assert response.status_code == 200

    result = response.json()
    assert result["operations"] == 1
    assert result["elements"] == 9
    assert result["minimum"] == 1
    assert result["maximum"] == 9
    assert result["mean"] == 5
    assert result["median"] == 5


def test_update_missing(client):
    response = client.put("/operations/999", json=DATA)
    assert response.status_code == 404


def test_delete_missing(client):
    response = client.delete("/operations/999")
    assert response.status_code == 404


def test_seed_data(tmp_path, monkeypatch):
    from src import seed

    engine = create_engine(
        f"sqlite:///{tmp_path / 'seed.db'}"
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)

    monkeypatch.setattr(seed, "SessionLocal", session)

    seed.seed()

    with session() as db:
        assert db.query(Matrix).count() == 2
        assert db.query(MatrixElement).count() == 18
        assert db.query(Operation).count() == 1

    engine.dispose()


def test_database_connection(tmp_path, monkeypatch):
    from sqlalchemy import event, text
    from src import database

    engine = create_engine(
        f"sqlite:///{tmp_path / 'connection.db'}"
    )

    event.listen(
        engine, "connect", database.enable_foreign_keys
    )

    monkeypatch.setattr(
        database, "SessionLocal", sessionmaker(bind=engine)
    )

    generator = database.get_db()

    try:
        db = next(generator)
        assert db.execute(
            text("PRAGMA foreign_keys")
        ).scalar() == 1
    finally:
        generator.close()
        engine.dispose()
