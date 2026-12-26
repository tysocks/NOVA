# Design principles

**Status:** established from the shipped UI and Preferences copy, unless a line says otherwise.  
**Source:** `backend/app/static/index.html` (`:root`, `html.light-mode`, Preferences “Theme” copy).  
**Rendered:** backend-only page, 2026-12-26. Desktop Qt chrome was not part of this pass.

## Intended experience

NOVA is a local desktop telemetry viewer. The interface is a dense analysis workspace, not a marketing page and not a multi-route web app.

Preferences → Theme says: “Choose the color theme used across the NOVA interface.” The implementation is a Notion-like dark theme by default, with a light theme. CSS comments name “Notion dark” and “Synnax-style” stacked forms. Those comments are the closest thing to a written visual reference. There is no separate design spec in the repo.

**Unverified:** whether “Notion” or “Synnax” is an approved brand target, or only a historical implementation note. Do not introduce new Notion or Synnax components. Match NOVA’s classes.

## What the product optimizes for

Established, from the layout and the workflows in `README.md`:

- **Efficiency.** One window. The rail, the list, and the plot stay on screen together. Primary action **Plot** is a rail button and `F5`.
- **Information density.** Sidebar rows are 27px. Section titles are small. Plot chrome (tabs, axes, legend) stays thin so the series can use the pane.
- **Calm chrome.** Surfaces are near-black or white. Emphasis is a slight fill (`--nova-hover`, `--nova-active`), not a saturated brand color. The accent token is a gray.
- **Direct manipulation.** Lists use click, Ctrl/Cmd-click, and Shift-click. Plots use wheel zoom, drag, double-click reset, and a right-click menu. Windows drag and resize.
- **Reuse.** Managers share one floating-window shell, one search row, and one create form. Plot views share one mosaic.

Balance: appearance stays quiet so a plotted series and its status colors can carry the meaning. Do not add decorative color, extra toolbars, or a second navigation model.

## Hierarchy

1. Plot workspace is the main surface (`--nova-view-bg`, full remaining width).
2. Sidebar lists are the selection surface (`--nova-sidebar-bg`).
3. Rail is navigation (`44px`, icon only, tooltips / `aria-label`).
4. Floating windows hold libraries, forms, export, and preferences. They do not dim the workspace.
5. One status toast reports success and failure. It is not a status bar.

Within a window: breadcrumb title, then either a searchable list or a large name field, then properties, then a single icon action at the bottom right (save or apply).

## Simplicity and consistency

- One visual language: the CSS variables on `:root`. Do not add a parallel palette for a new panel.
- One window type for tools: `openAppWindow`. The centered `#modalBackdrop` path still exists in `openModal` when `floating` is omitted. Current managers pass `floating: true`. New tools should use the floating window unless a short confirmation truly needs the centered modal.
- One toast: `setStatus`. Do not add a second notification stack.
- Icon buttons in the rail and section headers are 32px or 22px, transparent until hover.

## Whitespace

Chrome padding is tight: section headers `10px 10px 6px`, list rows `0 8px`, menu items `6px 10px`, window content often `10px 16px`. Form stacks use a larger gap (`14px`) and a 21px-scale name field. Do not insert large empty regions into the sidebar or the plot pane. Empty plot panes stay blank; guidance lives in the sidebar placeholder or the toast.

## Color and emphasis

- Chrome is neutral. Selected rows use `--nova-active`. Hover uses `--nova-hover`.
- Series color comes from `DEFAULT_APPEARANCE.plotColors` / `PLOT_THEMES`, not from `--nova-accent`.
- Semantic color is reserved for status: probe flags, summary pass/warn/fail, error toast, required asterisks. See `DESIGN_TOKENS.md`.
- Do not use color alone for a new status. Summary cells pair color with a status class; probe icons pair color with a tooltip. Current implementation is uneven (some tree errors are color-only).

## Predictability

- The same list gesture means the same thing in sidebar explorers: plain click replaces the selection, Ctrl/Cmd toggles, Shift extends (`applyExplorerSelection`).
- `+` in a section header creates or adds. A second icon button is a related add (calculated channel, range mask, ingest).
- Destructive deletes use `window.confirm` with the object name. There is no undo.
- Errors stay on the toast longer than success messages and use the `.error` treatment.

## Reuse before invention

Before adding markup, look for an existing class in `COMPONENT_LIBRARY.md`. The UI is one HTML file. A second button style or a second dialog shell becomes a permanent fork.

## Proposed, not approved

These are observations, not requirements:

- Give keyboard focus a visible style on rail and header buttons.
- Use one empty-state placement in the sidebar.
- Use one menu font size for the File menu and context menus.
- Close the top floating window with Esc, matching menus and custom selects.
- Show a chevron on property-row selects, or accept that those rows look like plain text and do not copy that pattern into a new form.

Do not implement these as drive-by restyles.
