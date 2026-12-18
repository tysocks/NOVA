from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_overhaul_stylesheet_is_served_as_css() -> None:
    response = client.get("/css/overhaul.css")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/css")
    assert ".workspaceHeader" in response.text


def test_css_route_rejects_missing_assets() -> None:
    response = client.get("/css/not-a-real-file.css")

    assert response.status_code == 404
