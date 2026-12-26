# Interaction patterns

**Source:** event handlers in `backend/app/static/index.html` (`applyExplorerSelection`, `toggleToolbar`, `setStatus`, `showContextMenu`, `PlotInteractions`, `SHORTCUT_ACTIONS`).  
**Rendered:** 2026-12-26, backend-only, for the gestures marked below. Qt-only dialogs were not operated.

Patterns marked **must stay consistent** are the ones a new list, window, or plot tool has to follow.

## Navigation

**Must stay consistent.**

- There is no router. Rail buttons call `toggleToolbar`. The active button collapses the toolbar body. (**Rendered.**)
- File is `#appMenuBtn`, `aria-haspopup="menu"`, toggling `#menu_file`. Esc closes that menu (`initMenus`).
- Plot views change inside the mosaic (tab click, Options view type). They do not change the URL.
- Managers open as floating windows and leave the workspace interactive. Focus is not moved into the window by a shared helper. **Current implementation.**

## Selection

**Must stay consistent** for explorer lists (`applyExplorerSelection` and the source-tree equivalent):

| Gesture | Result |
| --- | --- |
| Click | Replace selection with that row |
| Ctrl or Cmd click | Toggle that row |
| Shift click | Add the range from the anchor to the row |
| Empty selection | Often means “all” for plotting (README). Do not invent a new empty-means-none rule on an existing list without checking the feature. |

Selected rows use `.active` only. There is no checkbox column in sidebar lists.

Channel transfer uses the same modifiers inside the available list, then arrow buttons to move.

## Click and double-click

| Target | Click | Double-click | Right-click |
| --- | --- | --- | --- |
| Sidebar row | Select | Edit or rename where that list already does | Context menu |
| Plot tab | Focus view | Rename | Rename, Duplicate, Close |
| Plot background | Focus pane, tools | Reset zoom (`PlotInteractions`, not Plotly’s built-in) | Add, Remove, Define Range, Alignment, Copy |
| Manager row | Select | Apply or edit (configurations apply on double-click) | Context menu |
| Rail button | Toggle section or run Plot | — | — |

**Rendered context menus:** plot (Add, Remove, Define Range, Alignment, Copy); channel (Edit, Create Alias, Copy, Paste, Delete); source (Edit source, Delete, Create Ingest, Ingest Source); page (Rename, Delete); object trace (Edit Style, Delete). Blank list areas did not open a menu.

## Editing and submit

- Create forms commit from `#modalSaveBtn` / the icon action, not on blur of the name, except where a manager already saves a field on `change` (library path inputs).
- Preferences write through on each change (`readPreferencesDraft` → `applyPreferences`). No Apply button.
- Property tables in Options edit the focused plot immediately.
- Inline edit is limited: plot-tab and page rename, and some property cells. There is no general click-to-edit grid.
- `saveFn` returning `false` keeps the window open. That is the validation hook.

## Validation

- Required names use `.reqMark` and, on failure, `.formFieldHint` (`#eb5757`) or an error toast.
- There is no shared form-validator. Each window checks its own fields.
- A new form should not close on an invalid save.

## Destructive actions

**Must stay consistent.** `window.confirm` with the name and the consequence before:

- Reset scope (`resetActiveScope`)
- Delete page
- Permanent catalog delete
- Delete alias definition

Object delete and list delete also exist on Delete and context menus. Confirm is not universal for every remove (overlay delete from the menu is immediate in the current UI). When adding a destructive action that cannot be undone, use `confirm`. There is no undo stack and no trash.

## Context menus, drag, shortcuts

- Menus are `showContextMenu`. Submenus fly out (`.contextSubMenu`, `.flyLeft` when needed). They close on outside `mousedown` via `hideMenus`.
- Drag: sidebar resizer, window title, window grip, plot splitters, plot tabs (drop zones), range rows, summary editor rows, legend position. No file drag-and-drop onto the workspace.
- Shortcuts (`DEFAULT_SHORTCUTS`), rebinding in Preferences:

| Action id | Default | Behavior |
| --- | --- | --- |
| `plot` | F5 | Load active view |
| `plotAllVisible` | Shift+F5 | Load visible views |
| `delete` | Delete | Selected objects, else focused item |
| `preferences` | Ctrl+, | Open Preferences |
| `export` | Ctrl+Shift+E | Export window |
| `copyView` | Ctrl+Shift+C | Copy view image (Windows clipboard; other platforms fail in the service) |
| `copyChannels` / `pasteChannels` | Ctrl+C / Ctrl+V | Channel clipboard, not the system clipboard |
| `resetZoom` | Home | **Full scope reset**, same family as File → Reset Scope. Not plot-zoom reset. |
| `stitchRanges` | Ctrl+Shift+S | Stitch |
| `linkAxes` | Ctrl+Shift+L | Toggle linked X |

Shortcut handling ignores events whose target is `input`, `textarea`, `select`, or contentEditable (`shortcutActionForEvent`).

**Must stay consistent:** Home is scope reset. Plot zoom reset is double-click on the plot.

## Focus

- Custom select: Esc and outside click close `.novaSelectMenu`.
- File menu: Esc closes it.
- Floating windows: Esc does **not** close them. (**Rendered** for Preferences and managers.)
- Opening a window does not trap focus. Tab can leave the window and walk the rail. The first Tab stop is the hidden `#filePicker`. (**Rendered.**)

## Search, filter, sort

- Manager search filters that window’s list. It does not search the workspace.
- Database tag filter is local to Databases.
- No global sort control. Do not add a sort header style unless that table already has one.

## Pagination, multi-select, bulk actions

- No pagination. Lists scroll. Ingest and the data preview cap rows in the feature (preview drawer shows a bounded set; see the feature tree). Do not add page numbers.
- Multi-select is the list gesture above, plus the channel transfer.
- Bulk actions that exist: Delete on a multi-selection, Set Unit on selected channels, Plot all visible views. New bulk actions belong in the context menu or the section header, not a new toolbar row.

## Loading, errors, success

**Must stay consistent.**

- One toast. `setStatus(message)` success, `setStatus(message, true)` error.
- Do not open a dialog for a routine failure (missing source, missing rule, empty plot). The existing copy is a toast: “Select at least one source in Sources before plotting.”, “No folder selected.”, “No ingestion rules. Create one in File → Ingestion Rules.”
- Success copy is short and factual: “Ready.”, “Loaded N rows after masks.”, “Indexed N channel(s).”
- A second load while `loadInProgress` toasts “Load already in progress...” and returns.
- Errors are not inline in the plot pane.

## Optimistic updates and recovery

- List selection and Options edits update local state immediately and persist (`localStorage`, and libraries via API).
- Failed requests toast the error. There is no automatic retry UI and no undo.
- Project open reloads the page after apply (`applyNovaProject`). That full reload is existing behavior, not a pattern to use for ordinary edits.

## Plot pointer

Established in `PlotInteractions` (source; wheel and drag were not fully exercised in this pass):

- Wheel zooms. Ctrl/Cmd wheel pans X. Shift wheel pans Y.
- Double-click resets zoom.
- Drag on an axis or in the plot pans or box-zooms according to the tool.
- Edit mode (`body.nova-edit-mode`) switches the cursor to grab for overlays and disables box zoom until exit.
- Analysis tools set `body.nova-tool-active` (crosshair) and show `.nova-tool-hud`.

Plotly `scrollZoom` is off. Do not re-enable it beside the custom wheel handler.
