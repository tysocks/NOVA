# NOVA UI architecture

**Last verification date:** 2026-12-24  
**Last verified Git commit:** `01a98be5729d3446ac8c08de0d5842415500ec2e`

Primary source: `backend/app/static/index.html` (~30,346 lines) and `backend/app/static/js/nova-v3.js`.

Rendered inspection: backend-only page at `http://127.0.0.1:8000/` on 2026-12-24, 1440×900, headless Chrome. Desktop Qt chrome was not launched.

## Shell tree

```
Application Shell (.app)
├── Sidebar (#sidebar)
│   ├── Rail (#toolbarRail)
│   │   ├── File (#appMenuBtn)
│   │   ├── Sources / Channels / Masks / Ranges / Objects / Options / Pages
│   │   └── Plot (#loadBtn)
│   └── Toolbar body (#toolbarBody)
│       └── #section_{sources,channels,masks,ranges,objects,options,pages}
├── Resizer (#sidebarResizer)
└── Main
    └── Plot workspace (#plotWorkspace)
Global overlays
├── File menu (#menu_file)
├── Modal (#modalBackdrop)
├── Floating windows (#appWindowLayer)
├── Context menu (#contextMenu)
├── Mini menus (#sourceAddMenu, #channelAddMenu, #maskAddMenu)
├── Preview drawer (#previewDrawer, hidden by default)
└── Status toast (#statusToast)
```

```
+------+------------------+---------------------------+
| Rail | Toolbar panel    | Plot mosaic               |
| File | Sources/...      | [View 1] [+]              |
| ...  | lists + actions  | blank until Plot          |
| Plot |                  |                           |
+------+------------------+---------------------------+
                                      [toast]
```

## Rendered vs source

| Item | Source | Rendered |
| --- | --- | --- |
| Rail order | File, Sources…Pages, Plot | Match |
| File menu | 11 items in HTML | Match |
| Default panel | Sources section exists | Sources open on load |
| Status | `#statusToast`, no status bar | Toast; “Ready.” then errors |
| Sources `+` | `showAddSourceMenu` → `startFolderSourcePicker` | No menu; toast “No folder selected.” in browser |
| Ranges empty HTML | “Select sources with ranges, or create one with +.” | “Select sources that have been ingested or catalog tests.” |
| Options empty HTML | “Select a plot to edit its properties.” | Groups VIEW, PLOT, TIMESCOPE shown instead |
| Preferences | `openAppWindow` | Floating window; tabs Theme, Font & Text, Keyboard Shortcuts, Features, Directory, About |
| Theme | dark default, `html.light-mode` | Dark `#191919` |
| Fonts | Inter / DM Sans from Google Fonts | Fonts blocked in this environment; fallback sans |
| Plotly | CDN 2.35.2 | Loaded |
| Plot with no source | JS guard | Toast “Select at least one source in Sources before plotting.” |

No `@media` breakpoints. Sidebar width is drag-resized. Qt layout avoids `100vh`.

## Navigation

There is no URL router. One page. Rail buttons toggle `#section_*`. Clicking the active rail button collapses the toolbar body (observed). Pages/views switch inside the mosaic.

## Pages and views

| View | Route | Features | Draw |
| --- | --- | --- | --- |
| Time Scope | in-page `time` | `FT-PLOT-TIME` | `plotRows` |
| Stacked Scope | `strips` | `FT-PLOT-STRIPS` | `plotRows` + strip axes |
| Grid Scope | `grid` | `FT-PLOT-GRID` | `plotRows` + grid axes |
| Parametric | `parametric` | `FT-PLOT-PARAM` | `plotParametricRows` |
| Spectral | `spectral` | `FT-PLOT-SPECTRAL` | `plotSpectralRows` |
| Cursor | `cursor` | `FT-PLOT-CURSOR` | `renderCursorScope` |
| Summary | `summary` | `FT-PLOT-SUMMARY` | `renderSummaryPlot` |
| Legend | `legend` | `FT-PLOT-LEGEND` | HTML list |

Parent layout: page mosaic (`renderPlotWorkspace`). Data: selected sources/channels/masks/ranges. Actions: Plot, zoom, context menu. Loading: `loadInProgress` + toast. Empty: blank host / stub. Error: toast. Access: no roles.

## File menu windows

Configuration Manager, Databases, Units, Range Definitions, Ingestion Rules, Limits, Export, Preferences use floating windows or export UI. Save/Open Project use desktop save or `#filePicker`. Reset Scope confirms and clears session plot state.

## Forms and tables

Managers are HTML forms inside app windows. Loaded Data Preview drawer shows up to 200 rows. CSV preview tables appear in ingest/configure/edit (`csvPreviewSectionHtml`). Summary and Cursor are HTML tables, not Plotly.

## Shared components

`openModal`, `openAppWindow`, `renderList`, `setStatus`, `getJson`/`postJson`, list search pickers, context menus.

## Design system

CSS variables on `:root`, Notion-like dark/light. Inline CSS in `index.html`. No separate stylesheet. Plotly for charts.

## State

See `DATA_MODEL.md` frontend keys. Server libraries fetched on boot. Empty list selection often means “all” (README; not fully re-audited).

## Keyboard shortcuts (defaults)

| Action | Default | Handler note |
| --- | --- | --- |
| Plot | F5 | `loadActiveView` |
| Plot all visible | Shift+F5 | `loadAllVisibleViews` |
| Delete | Delete | objects or focused item |
| Preferences | Ctrl+, | |
| Export | Ctrl+Shift+E | |
| Copy view | Ctrl+Shift+C | |
| Copy/paste channels | Ctrl+C / Ctrl+V | |
| Reset scope | Home | action id `resetZoom` calls `resetActiveScope` |
| Stitch ranges | Ctrl+Shift+S | |
| Link X | Ctrl+Shift+L | |

Rebind in Preferences → Keyboard Shortcuts.

## Permissions-based visibility

No login. Hidden local catalog profiles are omitted from Sources. Native dialogs fail in a plain browser tab.

## Stale UI copy

`showMetadataModal` mentions “Click Chooch first.” Grep finds the function definition and no caller. Treat as dead copy (`UNVERIFIED` whether any dynamic caller exists).
