# Accessibility

**Status:** current implementation and limited rendered checks. This is not a conformance claim. No screen reader was used. Contrast was not measured with a tool. Desktop Qt was not launched.

**Source:** `backend/app/static/index.html` markup and CSS. **Rendered:** 2026-12-26, headless Chrome, keyboard and computed styles.

## What the UI already does

- `html lang="en"`.
- Rail is `nav` with `aria-label="NOVA toolbars"`. Each rail button has `aria-label` and `title`. Icons are `aria-hidden="true"`.
- File button: `aria-haspopup="menu"`, `aria-expanded`, `aria-controls="menu_file"`. The menu has `role="menu"` and items `role="menuitem"`.
- Many header icon buttons have `aria-label` (ingest, calculated channel, masks, pages). Some rely on `title` only (`#refreshSourcesBtn` “Reload selected sources…”, `#addSourceBtn` “Add folder”, `#addRangeBtn` “Add range”). `openAppWindow` **removes `title` from descendants** (`el.querySelectorAll("[title]").forEach((node)=>node.removeAttribute("title"))`). A control that only had `title` loses its name inside a window.
- Toast: `role="status"` `aria-live="polite"`. It is not `assertive`. Errors still go through the same node.
- Custom select button: `aria-haspopup="listbox"`. The hidden native `<select>` is `aria-hidden` and `tabIndex=-1`.
- Tag picker root: `aria-hidden="true"` until shown. Remove-tag buttons have `aria-label="Remove tag"`.
- Close buttons on windows use `aria-label="Close"` and an SVG.
- Preferences theme cards and shortcut badges are real `<button>`s. Feature options are native checkboxes with visible text.
- Disabled `.addBtn` uses the `disabled` attribute (refresh while a reload runs).

## Keyboard

**Rendered.**

- Tab order starts at the off-screen `#filePicker` (`left: -9999px`), then the rail, then sidebar header buttons.
- Rail and `.addBtn` have no visible focus style (`outline` is not set on them; many controls set `outline: none`). Native `:focus-visible` is true and the pixels do not change.
- Text inputs show a faint 2px ring (`rgba(255,255,255,0.06)` in dark mode) and a stronger border. Easy to miss.
- Selects and property rows suppress the focus ring on purpose (comment in CSS: Qt WebEngine geometry).
- `.item.focused { outline: none }`.
- Esc closes the File menu and `.novaSelect` menus. Esc does not close floating windows.
- Shortcuts in `DEFAULT_SHORTCUTS` work when focus is not in a field. See `INTERACTION_PATTERNS.md`.
- Menus are click-driven. Arrow-key menu traversal was not found and was not observed.

**Requirement for new controls:** an icon-only control needs an accessible name in `aria-label`, not only `title`. A control that can be reached by Tab needs a visible focus state that works in both themes, except where you are extending the Qt-sensitive select and you keep the same border treatment as `.novaSelectBtn:focus`.

**Proposed, not approved:** a `:focus-visible` ring for `.railBtn` and `.addBtn`, and removing `#filePicker` from the tab order (`tabindex="-1"`).

## Focus in dialogs

Floating windows do not trap focus, do not restore focus to the invoker, and do not close on Esc. The workspace behind them stays clickable. **Current implementation.** A new window should not pretend to be a modal unless it uses `#modalBackdrop` and actually moves focus.

The backdrop modal (only if `openModal` is called without `floating`) also has no focus trap in `openModal`.

## Names and semantics

- Sidebar sections are `<section>` with an `<h3>`. Preferences panel titles are also `<h3 class="prefsPanelTitle">`. The window title is an `<h4 class="modalTitle">`. Heading order is not a clean outline. Match the nearby heading tag; do not introduce an `<h1>` inside a window.
- Lists are `<div class="list">` with `<div class="item">`, not `<ul>` / `<li>`. **Current implementation.** New rows should match `.item` so selection styling works. Do not build a parallel `<ul>` skin.
- Menu items in the File menu are `<div role="menuitem">`, not `<button>`. They are not in the tab order.
- `+` and `↻` header controls are text, not SVG, on some buttons. Their accessible name is that character unless `aria-label` is set. Prefer SVG plus `aria-label` for new header buttons.

## Contrast and non-color status

Not measured. Qualitative notes from the tokens:

- Primary text on `#191919` / `#202020` is white at 90% opacity. Dim text is white at 44%. Dim-on-dark is the most likely contrast risk (placeholders, group labels, idle icons).
- Light mode uses ink `rgba(55,53,47,…)` on white and on `#f7f6f3`.
- Error toast pairs red text with a distinct fill. Summary status pairs a class, a word or value, and a color. Probe icons pair a color with a tooltip.
- Tree error (`.tree-error`, `.probe-schema`) is color `#eb5757` on the label with no icon. **Current implementation.** Do not add another color-only error in the tree.
- Active vs hover is a small fill difference (`0.055` vs `0.11` white). Selection is also weight 500 on `.itemPrimary`. Keep the weight change when you reuse `.item`.

Light-mode gaps: summary fills, probe icon colors, and the range marker blue have no `html.light-mode` overrides. Do not add more of those.

## Target size

- Rail buttons 32×32. Header `.addBtn` 22×22. Close 20×20 on compact windows. Tag remove 14×14. These are below a 24px target where noted. **Current implementation.** New header actions should use `.addBtn` (22px), not a smaller hit target. Do not shrink the rail button.

## Reduced motion

No `prefers-reduced-motion` handling. Existing motion is short (toast 0.28s, a few opacity fades). Do not add motion that conveys state by itself.

## Errors

- Toast is `aria-live="polite"`. A polite live region may not interrupt. **Unverified** with a screen reader.
- Field errors use `.formFieldHint` next to the field. They are not wired with `aria-invalid` or `aria-describedby`. **Current implementation.**
- `window.confirm` is exposed to assistive tech as a browser dialog. Prefer it for destructive confirms rather than a custom un-trapped window.

## Verification limits

- No screen reader, no contrast audit, no keyboard-only pass through every manager.
- Google Fonts did not load; font fallback can change wrapping and truncation.
- Native dialogs and the Qt host were not in the accessibility tree that was inspected.
- Do not write “WCAG compliant” for this UI or for a change that only follows these notes.
