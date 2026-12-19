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


def test_overhaul_explore_and_analysis_surfaces_are_mounted() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert 'id="sourceQuickSearch"' in response.text
    assert 'id="channelQuickSearch"' in response.text
    assert 'data-channel-browser-tab="available"' in response.text
    assert 'id="analysisLayersList"' in response.text
    assert 'id="closeInspectorBtn"' in response.text
    assert 'id="inspectorTitle"' in response.text
    assert 'data-toolbar="layers"' in response.text
    assert 'id="workspacePageTabs"' in response.text
    assert 'id="layoutModeBtn"' in response.text
    assert "b.draggable=true" in response.text
    assert 'if(!layoutEditing){ e.preventDefault(); return; }' not in response.text
    assert "z.dataset.dropZone=zone" in response.text


def test_overhaul_css_includes_channel_and_layer_components() -> None:
    response = client.get("/css/overhaul.css")

    assert response.status_code == 200
    assert ".channelAvailableRow" in response.text
    assert ".selectedChannelActions" in response.text
    assert ".analysisLayersList" in response.text
    assert ".layerAction" in response.text
    assert ".layerInspector" in response.text
    assert ".workspaceHeaderButton.primary.dirty" in response.text
    assert ".workspacePageTab" in response.text
    assert ".app.layout-editing .plotPane" in response.text
