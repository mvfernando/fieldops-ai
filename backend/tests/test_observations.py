from app.db import Base, get_db
from app.main import app
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from .conftest import make_png


def test_confirmation_persists_final_and_original_analysis(client):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    def override_get_db():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    try:
        analysis_response = client.post(
            "/api/analyse",
            data={"description": "The boiler makes an unusual noise."},
            files={"image": ("image.png", make_png(), "image/png")},
        )
        analysis = analysis_response.json()
        edited = {**analysis, "summary": "Edited by the human reviewer."}
        response = client.post(
            "/api/observations",
            json={
                "description": "The boiler makes an unusual noise.",
                "context": {"location": "utility room"},
                "original_analysis": analysis,
                "final_analysis": edited,
            },
        )

        assert response.status_code == 201
        record_id = response.json()["id"]
        assert (
            response.json()["original_analysis"]["summary"]
            != response.json()["final_analysis"]["summary"]
        )
        assert client.get("/api/observations").json()[0]["location"] == "utility room"
        assert client.get(f"/api/observations/{record_id}").status_code == 200
        assert client.delete(f"/api/observations/{record_id}").status_code == 204
        assert client.get(f"/api/observations/{record_id}").status_code == 404
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
