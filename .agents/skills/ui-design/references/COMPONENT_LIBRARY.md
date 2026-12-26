# Component library

NOVA has no component framework. “Components” are CSS classes and JS helpers in `backend/app/static/index.html`. Reuse them. Do not add a second button, dialog, or list style.

Feature ownership of each manager and view is in the feature tree. This file is the visual and interaction contract.

**Rendered:** the controls below were seen on 2026-12-26 unless marked unverified.

## Buttons

| Name | Class / API | Purpose | Visual | Use |
| --- | --- | --- | --- | --- |
| Rail button | `.railBtn` | Switch toolbar or open File / Plot | 32×32, transparent, icon 16px, hover `--nova-hover`, active `--nova-active` | Only in `#toolbarRail` |
| Header add | `.addBtn` | Section actions (`+`, ingest, refresh, delete) | 22×22, transparent, radius 4px | Sidebar headers. Disabled: opacity 0.35 |
| Icon button | `.iconBtn` | Compact icon action | 24×24 | Rare. Prefer `.addBtn` in headers |
| Window close | `.appWindowClose` | Close a floating window | 28×28 or 20×20, SVG × | Every closable window. Needs `aria-label="Close"` |
| Icon action | `.iconActionBtn` | Save or apply, icon only | 32×32, fill `rgba(255,255,255,0.12)`, 1px border | Bottom-right of create forms. Pair with `aria-label` |
| Text button | `button` element | Footer and dialog actions | Full width unless `.modalActions button` (`width: auto; min-width: 100px`) | “Reset All Defaults”, confirm rows |
| Menu row | `.menuAction`, `.contextItem`, `.miniMenuItem` | Menu command | Padding `6px 10px`, radius 4px, hover `--nova-hover` | Inside a menu surface only |

Default `button` rules set `width: 100%`. Icon buttons override that. A new button inside a form must override width or it will stretch.

**Inappropriate:** a filled primary button in the sidebar. Emphasis there is the rail active state, not a colored button.

## Inputs

| Name | Class | Notes |
| --- | --- | --- |
| Text input | `input` | Border `--nova-divider`, radius 4px, padding `6px 10px`, `0.875rem`, background `--nova-input-bg`. Focus: border `--nova-line` and a 2px ring. |
| Form name | `.formNameInput` | Borderless, bottom border only, `1.5rem` / 600. The name of a create form. |
| Search | `.searchInput` | Magnifier SVG at 10px, `padding-left: 30px`. Used in manager toolbars and pickers. |
| Number | `input[type=number]` | Preferences font size. No spinner styling. |
| Textarea | `.objPropTextarea` | Min-height 64px, resize vertical. Overlay text. Not a general form control. |
| Checkbox | `input[type=checkbox]` inside `.formCheckRow` or a preferences row | Native checkbox. Width must be reset (`width: auto`) because `input` is `width: 100%`. |
| Field | `.formField` > `label` + control | Label `0.72rem` dim. Required mark `.reqMark`. Hint `.formFieldHint` in `#eb5757`. |
| Suffix | `.inputWithSuffix` | Input plus a 34px unit or icon button. |
| Disabled text | attribute `disabled` | Used for immutable ids and paths. No dedicated disabled color beyond the browser. |

**Absent:** radio buttons, toggle switches, date pickers, time pickers, sliders (plot zoom is pointer interaction, not a slider component).

## Selects

Two implementations. Pick the one the surface already uses.

1. **Bordered select** — native `select` / `.formSelectStable` / `.novaSelect` in a `.formField`. Height 34px, chevron SVG, padding-right 30px. `mountNovaSelect` hides the native control and shows `.novaSelectBtn` plus a fixed `.novaSelectMenu` (z-index 400, max-height 240px). Focus does **not** use a ring. Selected item: `.novaSelectItem.selected` with `--nova-active` and weight 500.
2. **Property-row select** — inside `.rangeMetaTable`, `#optionsProps`, `#export_props`, ingest properties. The same `.novaSelect` is stripped: no border, no chevron, height 30px, transparent background. **Current implementation:** the row looks like plain text until it is opened. Do not copy that into a new bordered form. Do reuse it inside an existing property table.

Multi-check items use `.novaSelectItem.multiCheck` (a drawn box, not a native checkbox).

## Lists and trees

| Name | Class | Contract |
| --- | --- | --- |
| Explorer row | `.item` | Height 27px, radius 4px, `.itemPrimary` ellipsis. Hover `--nova-hover`, selected `--nova-active`, weight 500 when active. Adjacent selected rows square their shared corners. |
| Meta row | `.itemRow` | Taller, meta line visible. Ranges. |
| Tree row | `.treeRow` | Indent `--depth * 14px`, `.treeTwist` 16px, `.treeIcon` 14px. |
| Selectable modal row | `.selectRow` | Same 27px metrics inside `.modalList`. |
| Empty | `.empty` | Dim, `0.85rem`, inside the list. |
| Sidebar placeholder | `.toolbarPlaceholder` | Dim, `0.8rem`, after the list (bottom). |
| Object row | `.objItem` | Swatch or trace preview, label, `.objEye`. Hidden objects strike through. |
| Category | `.objCategoryHeader` | Uppercase `h4` plus count. |

`renderList(id, items, emptyText)` is the helper for simple lists. Trees use their own renderers (`renderSourcesTree`, `renderRangesList`, `renderObjectsList`).

Selection styling is `.active`. `.item.focused { outline: none }` removes a focus ring. See accessibility.

## Menus

| Name | Class | Notes |
| --- | --- | --- |
| File menu | `#menu_file.menuDropdown` | `role="menu"`, min-width 220px, padding 4px, radius `--nova-radius-md`, shadow. `.menuSep` between groups. |
| Context menu | `#contextMenu.contextMenu` | Built by `showContextMenu`. Submenus `.contextSubMenu`. Checked items `.menuChecked` with a `✓` prefix. |
| Mini menu | `#sourceAddMenu`, `#channelAddMenu`, `#maskAddMenu` | `.miniMenu`. Disabled item opacity 0.55. **Current implementation:** Sources `+` does not show this menu; it starts the folder picker. The nodes still exist. |
| Tag / list picker | `#dbTagPicker`, `#listSearchPicker` | `.dbTagPicker`, search plus list, z-index 260. |

## Windows and dialogs

| Name | API | Notes |
| --- | --- | --- |
| Floating window | `openAppWindow(title, html, saveFn, layoutOpts)` | The standard shell. `closable: true` adds the ×. `size` selects `APP_WINDOW_SIZES`. |
| Modal entry | `openModal(...)` | If `layout.floating`, calls `openAppWindow`. Otherwise shows `#modalBackdrop`. |
| Close | `closeModal()` | Closes the top `dialogCloseStack` entry. |
| Actions | `#modalSaveBtn`, `#modalSaveCloseBtn`, `#modalCancelBtn` | Wired by `wireModalActions`. Save-and-close stays open if `saveFn` returns `false`. |

Title helper pattern: icon + text + `.modalTitleSep` chevron + leaf (`limitsWindowTitleHtml`, and the same shape for other managers).

**Absent:** a drawer-style sheet other than `#previewDrawer`. No popover component other than menus, tag picker, probe tooltip, and icon picker. No toast stack.

## Tags, badges, status

- `.dbTagChip` — height from `0.84rem` text, padding `2px 8px`, radius 4px, colors from `--tag-bg`, `--tag-bd`, `--tag-fg`. Removable chips show × after a hover delay.
- `.itemBadge` — 14px icon at the end of a row (calculated channel).
- `.objTypeBadge` — tiny uppercase type label.
- `.probeFlagIcon` — 16px status icon with `#probeFlagTipFloat` tooltip.
- Summary classes — `.summaryOk`, `.summaryWarn`, `.summaryFail`, `.summaryError`, `.summaryLow`, `.summaryHigh`, `.summaryMissing`. Color plus class name. Editor status cells also fill the background.

## Tables

- Generic `table` / `th` / `td` — preview drawer. Header dim, `0.72rem`, row `0.8rem`, nowrap, bottom border `--nova-divider`.
- `.ingestPreview table` — sticky header, horizontal scroll, unit caption `.ingestPreviewUnit`.
- `.summaryResultTable` — sticky header, status colors on the value cell.
- `.summaryEditorTable` — spreadsheet-like, sticky head, drag handle, column resizer.
- `.prefsShortcutTable` — command and key badge.
- `.plotStubTable` — Cursor view.

**Absent:** a data-grid component, pagination, sortable-header component. Sorting, where it exists, is feature-specific.

## Tabs

- Plot tabs: `.plotTab` / `.plotTab.active` with a 2px bottom border in `--nova-text`. Not a page-level tab bar.
- Preferences nav: `.prefsNavItem` / `.active`, full-width, left aligned, not tabs in markup.

**Absent:** breadcrumbs as a component. Window titles imitate a breadcrumb with chevrons. **Current implementation:** Limits create is “Limits › Create”; other create windows include “Manager” in the chain. Do not invent a third title pattern; match the manager you are editing.

## Feedback

| Name | API / class | Behavior |
| --- | --- | --- |
| Toast | `setStatus(text, isError, {durationMs, force})` on `#statusToast` | One toast. Success ~2s, error ~4s and `.error` (red text, dark red fill). `role="status"` `aria-live="polite"`. A sticky error blocks a later non-error until `force` or `clearStatusError`. |
| Confirm | `window.confirm` | Reset scope, delete page, delete catalog row, delete alias. Browser chrome, not styled. |
| Empty | `.empty`, `.toolbarPlaceholder`, `.summaryEmpty`, `.dbTagPickerEmpty` | Dim sentence. No illustration. |
| Loading | `setStatus("…")`, `.treeRow.tree-loading` (italic dim), `.ingestPreviewPane.is-busy`, `loadInProgress` guard | No spinner component and no progress bar. Refresh disables `.addBtn` while working. |
| Error | toast `.error`, `.ingestPreviewMessage.is-error`, `.tree-error` | |

## Plot chrome

Not reusable HTML widgets, but they are the chart surface:

- Plotly 2.35.2, `modebar` off, custom wheel zoom in `PlotInteractions`.
- `.nova-tool-hud` for analysis-tool readouts.
- `.nova-zoom-select` marquee.
- `.plotLegendList` for the Legend view (HTML, not Plotly).
- `.plotStub` for non-Plotly views.

## Search

`.searchInput` filters manager lists. `#listSearchPicker` is a floating search list. There is no global search and no command palette.

## File upload

`#filePicker` is a hidden `<input type="file">` for Open Project in the browser. Desktop pickers go through `/api/desktop/pick-folder`, `pick-files`, and `save-file`. There is no drag-and-drop file drop zone on the workspace. **Unverified:** native dialogs were not shown in the browser; the server returned cancelled and the toast was “No folder selected.”

## Absent on purpose (do not add one to “complete the set”)

Switches, radios, date/time fields, breadcrumbs, pagination, skeleton loaders, banner alerts, snackbar stacks, app-wide command palette, avatar, card grid, and a design-system package. Cards exist only as `.summaryMetricCard` and `.prefsThemeCard`.
