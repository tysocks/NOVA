from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_overhaul_stylesheet_is_served_as_css() -> None:
    response = client.get("/css/overhaul.css")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/css")
    assert ".pageTabBar" in response.text


def test_css_route_rejects_missing_assets() -> None:
    response = client.get("/css/not-a-real-file.css")

    assert response.status_code == 404


def test_ui_preview_renders_shared_tokens_and_both_themes() -> None:
    response = client.get("/ui-preview")

    assert response.status_code == 200
    assert 'href="/css/tokens.css"' in response.text
    assert 'href="/css/overhaul.css"' in response.text
    assert 'data-nova-theme="dark"' in response.text
    assert 'data-nova-theme="light"' in response.text
    assert 'id="componentSetTemplate"' in response.text
    assert "Ready to plot" in response.text


def test_shared_theme_tokens_are_served_as_css() -> None:
    response = client.get("/css/tokens.css")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/css")
    assert "--nova-view-bg:" in response.text
    assert '[data-nova-theme="light"]' in response.text


def test_overhaul_explore_and_analysis_surfaces_are_mounted() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert 'href="/css/tokens.css"' in response.text
    assert 'id="sourceQuickSearch"' in response.text
    assert 'id="channelQuickSearch"' in response.text
    assert 'data-channel-browser-tab="available"' in response.text
    assert 'id="analysisLayersList"' in response.text
    assert 'id="closeInspectorBtn"' in response.text
    assert 'id="inspectorTitle"' in response.text
    assert 'data-toolbar="layers"' in response.text
    assert 'id="workspacePageTabs"' in response.text
    assert 'id="layoutModeBtn"' in response.text
    assert 'aria-keyshortcuts="Control+1"' in response.text
    assert 'aria-keyshortcuts="Control+K"' in response.text
    assert 'id="sidebarCollapseBtn"' in response.text
    assert 'id="sidebarOverlayBackdrop"' in response.text
    assert 'aria-keyshortcuts="Control+B"' in response.text
    assert 'role="status" aria-live="polite"' in response.text
    assert 'role="combobox"' in response.text
    assert 'id="reviewViewsList"' in response.text
    assert 'id="reviewExportBtn"' in response.text
    assert 'id="libraryWorkspace"' in response.text
    assert 'data-library-category="configurations"' in response.text
    assert 'id="libraryWorkspaceRows"' in response.text
    assert "function createReviewView(viewType)" in response.text
    assert "function shortcutTargetIsEditable(target)" in response.text
    assert "function setSidebarCollapsed(collapsed" in response.text
    assert "function closeContextSidebar()" in response.text
    assert "function sidebarUsesOverlay()" in response.text
    assert 'nova.sidebarCollapsed.v1' in response.text
    assert '"4":"libraries"' in response.text
    assert "async function refreshLibraryWorkspace" in response.text
    assert 'createReviewView(btn.getAttribute("data-review-view"))' in response.text
    assert "bindPlotTabPointerDrag(b, p, leaf)" in response.text
    assert "tab.draggable=false" in response.text
    assert 'class="workspaceHeader"' not in response.text
    assert 'id="novaOnboarding"' not in response.text
    assert "Ready to plot" in response.text
    assert "z.dataset.dropZone=zone" in response.text


def test_overhaul_css_includes_channel_and_layer_components() -> None:
    response = client.get("/css/overhaul.css")

    assert response.status_code == 200
    assert ".channelAvailableRow" in response.text
    assert ".selectedChannelActions" in response.text
    assert ".analysisLayersList" in response.text
    assert ".layerAction" in response.text
    assert ".layerInspector" in response.text
    assert ".railBtn.dirty::after" in response.text
    assert ".railTooltip" in response.text
    assert ".railBtn:focus-visible .railTooltip" in response.text
    assert ".sidebar.sidebar-collapsed .toolbarBody" in response.text
    assert ".sidebarOverlayBackdrop.show" in response.text
    assert "--nova-overlay-scrim:" in response.text
    assert "--nova-panel-shadow-edge:" in response.text
    assert "--nova-success: #167a63;" in response.text
    assert "--nova-danger: #b42330;" in response.text
    assert "--nova-control-height: max(30px, 2rem);" in response.text
    assert "--nova-table-row-height: max(36px, 2.25rem);" in response.text
    assert "background: var(--nova-overlay-scrim);" in response.text
    assert "box-shadow: var(--nova-panel-shadow-edge);" in response.text
    assert ".libraryWorkspaceManage" in response.text
    assert "white-space: nowrap;" in response.text
    assert "justify-content: flex-start;" in response.text
    assert ".libraryWorkspaceHeading { flex: 0 0 auto; }" in response.text
    assert ".plotEmptyState" in response.text
    assert ".reviewCreateGrid" in response.text
    assert ".reviewViewRow.active" in response.text
    assert '.app[data-workspace="libraries"] .libraryWorkspace' in response.text
    assert ".libraryWorkspaceTable" in response.text
    assert ".workspacePageTab" in response.text
    assert ".app.layout-editing .plotPane" in response.text
