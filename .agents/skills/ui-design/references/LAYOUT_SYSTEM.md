# Layout system

**Hierarchy and navigation** live in `.agents/skills/feature-tree/references/UI_ARCHITECTURE.md`. This file is only the geometry and how new UI sits in it.

**Source:** layout CSS (`.app` through `.plotWorkspace`) and `openAppWindow` / `APP_WINDOW_SIZES` in `backend/app/static/index.html`.  
**Rendered:** 2026-12-26, `http://127.0.0.1:8000/`, 1440×900, 900×600, and 600×400. Qt window frame was not inspected.

## Shell

The page is one flex column (`body`) and one flex row (`.app`). It avoids `100vh` / `100vw` because Qt WebEngine can report a stale viewport.

```text
+------+------------------------+----------------------------------+
| Rail | Toolbar body           | Plot workspace                   |
| 44px | 248px (180–520)        | flex, view background            |
|      | section header + list  | tabs + pane(s)                   |
+------+------------------------+----------------------------------+
                                                         [toast]
```

```text
.app
├── aside.sidebar#sidebar
│   ├── nav.toolbarRail#toolbarRail
│   └── .toolbarBody#toolbarBody
│       └── section.toolbarSection#section_*
├── #sidebarResizer
└── main.main
    └── #plotWorkspace
```

Global overlays (not in the row): `#menu_file`, `#modalBackdrop`, `#appWindowLayer`, `#contextMenu`, mini menus, `#previewDrawer`, `#dbTagPicker`, `#listSearchPicker`, `#statusToast`.

**Established:** Sources is the open toolbar on first load. Clicking the active rail button sets the toolbar to `null` and hides `.toolbarBody` (sidebar collapses to the rail). There is no URL router.

## Rail

- Width 44px, `flex-direction: column`, `gap: 2px`, padding `6px 0 10px`.
- Buttons `.railBtn` 32×32, radius 6px, icon 16px.
- Divider `.railDivider` 18×1px.
- `.railSpacer` pushes Plot (`#loadBtn`) to the bottom.
- Order is owned by the feature tree. Do not reorder it here.

## Toolbar body

- Shown only when `.sidebar.toolbar-open`.
- Width 248px by default; persisted in `localStorage` key `nova.toolbarBodyWidth.v1`; drag range 180–520 via `#sidebarResizer` (4px hit target, `col-resize`).
- One `.toolbarSection.active` at a time, column flex, `min-height: 0`.
- Header: `.toolbarSectionHeader` with `h3` and `.headerBtns`.
- List: `.list` flexes and scrolls. Scrollbars are hidden (`.list { scrollbar-width: none }`).
- Placeholder: `.toolbarPlaceholder` is a sibling **after** the list, so Ranges and Objects hints sit at the bottom. Sources, Channels, and Masks put their empty copy **inside** the list (`.empty`), so it sits at the top. Options renders groups and the placeholder stays hidden. **Current implementation.** New sidebar sections should put empty copy in the list (top), unless the section already uses `#…Placeholder`.

## Plot workspace

- `#plotWorkspace` fills `.main`.
- A single pane has margin `5px` and `.plotPane` radius 10px, border transparent until `.focused` (white 14% dark, ink 18% light).
- Mosaic: `.plotSplit.row|col`, `.plotSplitChild` padding 5px, `.plotSplitter` 4px (`col-resize` or `row-resize`).
- Tabs: `.plotTabs` min-height 26px, horizontal scroll, `.plotTab` plus `.plotAdd`.
- Host: `.plotHost` fills the pane. Empty hosts have no centered message.
- Stub views (Cursor, Summary, Legend, parametric picker) use `.plotStub` with padding `18px 20px` and scroll.

Drop zones (`.plotDropZone`) cover center and the four edges while a tab is dragged. They are an interaction overlay, not a permanent layout.

## Windows

`openAppWindow` creates `.appWindow` on `#appWindowLayer` (`pointer-events: none` on the layer, `auto` on the window). Windows are centered, then cascaded by 22px. They are draggable from `.appWindowHeader` and resizable from `.appWindowResize`. They do **not** dim the page.

| Size key | Pixels | Typical content |
| --- | --- | --- |
| `default` | 520×560 | Library managers |
| `modalPreferences` | 820×560 | Preferences |
| `modalChannels` | 960×560 | Channel transfer |
| `modalDbSource` | 960×640 | Database source |
| `modalSourceForm`, `modalAliasForm` | 598×auto (min 280) | Name + fields |
| `modalIngest` | 598×720 | Ingest |
| `modalRangeDef` | 640×720 | Range definition |
| `modalMask` | 360×500 | Mask |
| `modalExport` | 360×280 | Export |
| `modalNarrow` | 260×340 | Small pickers |
| `modalScale` | 420×520 | Scale picker |

Title row: icon, label, chevron separator (`.modalTitleSep`), leaf label, close button `.appWindowClose` 28×28 (20×20 on compact forms).

Body: `.appWindowBody` column; `.appWindowContent` scrolls; `.modalActions` stays at the bottom.

Preferences is a nested shell, not a list manager:

```text
+------------------+-------------------------------+
| .prefsNav 196px  | .prefsPanels                  |
| Theme            | title, description, rows      |
| Font & Text      |                               |
| ...              |                               |
+------------------+-------------------------------+
| .prefsFooter  Reset All Defaults                 |
+--------------------------------------------------+
```

## Centered modal

`.modalBackdrop` is `position: fixed; inset: 0`, flex-centered, z-index 60. `.modal` is `min(760px, 92vw)`, radius `--nova-radius-lg`, max-height `82vh`. Size classes (`.modalChannels`, `.modalMask`, …) mirror the window sizes.

**Current implementation:** `openModal` forwards to `openAppWindow` when `layout.floating` is true. The workflow constants (`WF`, `WF_CFG`, `WF_CHANNELS`, …) set `floating: true`. The backdrop path remains for a call that omits it. Rendered managers, export, and preferences were floating windows with no backdrop.

## Preview drawer

`#previewDrawer.drawer`: fixed, `left/right/bottom: 12px`, max-height `44vh`, radius on the top corners, z-index 40. Hidden unless `.show`. Table scrolls in `.tableWrap` (max-height `34vh`). **Unverified in this pass:** the drawer was not opened; it is hidden by default and is not part of the empty-app walk.

## Page header, toolbars, grids

There is no app-level page header and no top toolbar. The section header **is** the page header for a sidebar tool. Window title bars are the headers for managers.

Grids that exist:

- `.modalGrid` — 2 columns, gap 10px, padding 12px.
- `.channelTransferGrid` — `1fr auto 1fr`.
- `.formFieldRow` — fixed 150px fields, or `.formFieldRowGrow`.
- `.prefsThemeCards` — 2 columns.
- `.limitThresholdHeader` — value / direction / type / remove.
- `.summaryEditorTable` — fixed layout, sticky header, column resize handle.

## Scroll and sticky

- `body` is `overflow: hidden`. The page does not scroll.
- Sidebar lists scroll with hidden scrollbars.
- Window content scrolls (thin scrollbar on range-definition and ingest preview; hidden on alias lists).
- Summary and generic table headers stick to the top of their scroller.
- Ingest preview headers stick.

Do not turn on `body` scroll. A new long form scrolls inside `.appWindowContent`.

## How a new surface fits

1. If it is selection for the current plot, add a toolbar section. The feature tree must record the rail entry. Visually: `.toolbarSection`, header, `.list`, empty string inside the list.
2. If it is a library or a long form, open an `openAppWindow` with an existing `APP_WINDOW_SIZES` key. Do not invent a new width unless the content cannot use 520, 598, or 960.
3. If it is a view of data, add a view type inside the mosaic (feature tree) and render into `.plotHost` or `.plotStub`. Do not add a second workspace next to `#plotWorkspace`.
4. If it is feedback, call `setStatus`. Do not pin a new bar to the bottom.

## Responsive behavior

**Established:** no breakpoints. Flex and `min()` widths (`min(760px, 92vw)`, `min(420px, calc(100vw - 28px))` on the toast) keep overlays on screen. At 900×600 the sidebar stayed 293px (44 + 248 + border) and the plot column absorbed the shrink. A window wider than the viewport is shifted, not restacked.

Do not add a phone layout unless a design change is approved and recorded. The desktop shell is the product.
