# Page patterns

NOVA is one page. These are the recurring **surfaces** inside that page, not routes. Navigation between them is in `.agents/skills/feature-tree/references/UI_ARCHITECTURE.md` (rail ids, `VIEW_TYPES`, File menu).

**Rendered:** 2026-12-26, backend-only, except where noted.

## Analysis workspace (the shell)

**Demonstrated by:** the app on load.

```text
Rail | Sidebar section | Plot mosaic
     | header + list   | [View 1] [+]
     | empty or rows   | blank pane until Plot
```

- Header: the section `h3`, not a document title.
- Primary action: Plot on the rail (`#loadBtn`, `F5`). Shift+click and Shift+F5 plot every visible view.
- Secondary actions: the section’s `.headerBtns`.
- Content: the focused view.
- Loading: toast “Reloading…”, “Loaded N rows…”, or “Load already in progress...”. `loadInProgress` blocks a second load. No pane spinner.
- Empty plot: blank `.plotHost`. Guidance is the sidebar empty copy, not a message in the pane.
- Error: red toast. The pane stays as it was.
- Responsive: plot column shrinks; rail and sidebar do not reflow.

## Sidebar explorer

**Demonstrated by:** Sources, Channels, Masks, Ranges, Objects, Pages.

- Header with the feature name and 22px actions.
- Scrollable `.list`.
- Empty copy either in the list (Sources “No sources yet…”, Channels “No channels added.”, Masks “No masks added.”) or in `.toolbarPlaceholder` (Ranges “Select sources that have been ingested or catalog tests.”, Objects “Plot data or add overlays to see objects here.”).
- Pages is not empty on load: one row, “Page 1”.
- Click selects. Right-click opens `#contextMenu`. Double-click edits or renames, depending on the list (source, manager row, page, plot tab).

**Options is not this pattern.** It renders property groups (`VIEW`, `PLOT`, `TIMESCOPE`, and other view groups) even when nothing has been plotted. The HTML placeholder “Select a plot to edit its properties.” is not what the page shows. **Current implementation.**

## Plot mosaic and view types

**Demonstrated by:** View 1 and the view-type list in Options.

Parent structure is always the mosaic (`renderPlotWorkspace`). The leaf is one of:

| UI label | Id | Presentation |
| --- | --- | --- |
| Time Scope | `time` | Plotly time series |
| Stacked Scope | `strips` | Plotly, one strip per channel |
| Grid Scope | `grid` | Plotly tiles |
| Parametric | `parametric` | Plotly, channel vs channel, stub picker until configured |
| Spectral | `spectral` | Plotly frequency |
| Cursor | `cursor` | HTML table (`.plotStubTable`), not Plotly |
| Summary | `summary` | HTML table (`.summaryResultTable`) |
| Legend | `legend` | HTML swatch list (`.plotLegendList`) |

Tabs: double-click renames, drag retargets, context menu Rename / Duplicate / Close, `+` adds a view.

**Rendered plot (limited):** a Time Scope with two channels showed a Plotly line chart, legend top-left, grid, shared right-hand y-axis titled “unitless”, and no modebar. The x-axis showed a clock time rather than the CSV’s `time_s` values. That axis labeling is data behavior, not a chrome pattern to copy blindly. The plot was produced with a DuckDB compatibility shim because this environment’s DuckDB 2.x client failed `Connection.arrow()` on the default server. Treat the chrome (legend, grid, tab, toast “Loaded … rows”) as observed and the axis values as unverified product intent.

## Library manager

**Demonstrated by:** File → Configuration Manager, Databases, Units, Range Definitions, Ingestion Rules, Limits.

```text
+--------------------------------------+
| icon  Name › Manager            [×] |
| [Search...............] [filter] [+]|
| rows or "No … yet. Use + to create" |
|                                grip |
+--------------------------------------+
```

- Window `520×560`, floating, no backdrop.
- Search `.searchInput`. Databases adds a tag filter button.
- Empty list copy is top-left in the list.
- `+` opens a create window, cascaded, on top of the manager.
- Units is not empty on a fresh profile: a built-in Temperature row (name ~16.8px, meta “K · 2 translations” dim).

## Create / edit form

**Demonstrated by:** Configurations › Manager › Create, and the matching create windows.

```text
+--------------------------------------+
| icon  Name › Manager › Create  [×] |
| LABEL*                               |
| [ large name field            icon ] |
| hint or property rows                |
|                              [save] |
+--------------------------------------+
```

- Width about 598px, height auto.
- `.formNameInput` for the name. Required asterisk `.reqMark`.
- Properties that are choices use the borderless property-row select.
- Commit is `.iconActionBtn` (floppy or check), bottom right, icon only.
- A validation failure should keep the window open (`saveFn` returns `false`) and use `.formFieldHint` or `setStatus(..., true)`.

**Current implementation:** calculated-channel name is pre-filled `channel_formula` and the window opens with no source selected. Add Channel refuses with a toast until a source is selected. Those are not two approved form rules; match the window you are editing.

**Current implementation:** Limits create title omits “Manager” (`limitsWindowTitleHtml("Create")`). Other managers include it.

## Transfer picker

**Demonstrated by:** Channels › Add (`960×560`).

```text
Source [ select ]
Available              [→] [←]     Selected
......................              ......................
                                              [check]
```

- `.channelTransferGrid`.
- Rows are `.selectRow`. Already-chosen rows stay in Available, dimmed (`.disabled`, opacity 0.55) with a “selected” suffix.
- Ctrl/Cmd click multi-selects. Arrows move. Check applies and closes on success.
- Toast “Indexed N channel(s).” on open, “Selected N channel key(s).” on apply.

## Settings

**Demonstrated by:** File → Preferences, or Ctrl+Comma.

- `820×560`, nav 196px, panels, footer “Reset All Defaults”.
- Sections: Theme (two `.prefsThemeCard`s), Font & Text (family select with chevron, size number), Keyboard Shortcuts (table of `.prefsKeyBadge`), Features (native checkboxes), Directory (path plus 34px browse button), About (version, source).
- Changes apply immediately (`applyPreferences`), not on a save button.
- Reset closes and reopens the window and toasts “Preferences reset to defaults.”

## Export

**Demonstrated by:** File → Export. Small window `360×280`, title “Export”, a Properties block (Target, Format) as borderless rows, floppy icon to commit. Not a wizard.

## Ingest

**Demonstrated by:** source context menu “Create Ingest”, and the ingest button when rules exist.

- With **no** ingestion rules, the ingest button does not open a window. It toasts “No ingestion rules. Create one in File → Ingestion Rules.” (**Rendered.**)
- With a rule, the window is `modalIngest` (598×720): name, property rows, channel list, range list, CSV preview table (`.ingestPreview`, max-height up to 40vh inside the window). **Preview table styling is established in CSS; a populated preview was not part of this pass.**

## Confirmation

Destructive resets and deletes use the browser `confirm` dialog, not a NOVA-styled modal. Copy includes the object name and the consequence (“Reset NOVA? This clears all views…”).

## Patterns that do not exist

Dashboard, admin, multi-step wizard page, split code editor, separate detail route, and a settings route. Do not add them as pages. A new analytical tool is a sidebar section, a view type, or a floating window.
