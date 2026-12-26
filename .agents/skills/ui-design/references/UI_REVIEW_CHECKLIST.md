# UI review checklist

Use this after a UI change, on the rendered app when it can be launched. Classify each miss:

- **Blocking** — breaks the shell, a task, theme, or an existing convention on that surface. Fix before the change is done.
- **Recommended** — visible inconsistency with a convention this skill calls established. Fix unless the change notes explain why.
- **Informational** — matches current implementation that this skill already calls inconsistent, or a proposed improvement. Do not block, and do not silently “clean up” unrelated UI.

## Visual consistency

- The change uses classes from `COMPONENT_LIBRARY.md` instead of a new button, list, or window. **Blocking** if it adds a second shell.
- Sidebar headers stay `0.78rem` / 600. Form names stay `.formNameInput`. Group labels stay uppercase `0.72rem`. **Recommended**
- Empty copy sits where that section already puts it (in-list vs `.toolbarPlaceholder`). **Informational** if you matched the local pattern; **Recommended** if a new section pins its only hint to the bottom without a reason.
- Icon-only actions are 16px SVG in the rail and 12px SVG in `.addBtn`, with an accessible name. **Recommended**

## Typography

- New `rem` sizes are from `TYPOGRAPHY.md`. **Recommended**
- Row text truncates with ellipsis; rows stay 27px. **Blocking** if a sidebar row wraps and grows the list metric.
- Uppercase is limited to group kickers. **Recommended**

## Spacing and alignment

- Padding matches the surface (list `0 8px`, section header `10px 10px 6px`, form stack `14px 16px`, menu `6px 10px`). **Recommended**
- Windows use an `APP_WINDOW_SIZES` key. **Recommended** if a new width appears without a reason.
- Actions in a form sit in `.modalActions`, right aligned. **Recommended**

## Color and tokens

- Chrome colors are `var(--nova-…)`. **Blocking** if a new hex background, border, or text color is hardcoded and a token exists.
- Dark and light both work. `html.light-mode` covers any new status color. **Blocking** if light mode leaves new text or a new fill unreadable.
- Series color comes from `plotColors` / `PLOT_THEMES`, not `--nova-accent`. **Recommended**
- Semantic color is not the only signal. **Recommended**

## Reuse and duplication

- No new CSS framework, icon font, or dialog implementation. **Blocking**
- `openAppWindow` / `openModal` with `floating: true` for a new tool window. **Blocking** if a new overlay root is added.
- Feedback goes through `setStatus`. **Blocking** if a second toast or banner is added.

## Layout and navigation

- The feature tree is updated if a rail item, view type, or manager was added. This skill is updated only if a visual convention changed. **Blocking** if the structure changed and the feature tree was not.
- The shell is still rail + toolbar + plot. `body` does not scroll. **Blocking**
- No new `@media` breakpoint was added as part of an unrelated change. **Recommended**

## Interaction

- Explorer selection is click / Ctrl-click / Shift-click. **Blocking** if a new list invents a different gesture.
- Destructive actions that cannot be undone use `confirm` with a specific noun. **Recommended**
- Invalid save does not close the window. **Blocking**
- Plot zoom reset remains double-click. Home remains scope reset. **Blocking** if those are swapped.
- Menus and custom selects still close on Esc and outside click. **Recommended**

## States

- Loading: toast and, if a button starts the work, `disabled` until it finishes. **Recommended**
- Empty: a dim sentence, no illustration. **Recommended**
- Error: `setStatus(message, true)`, not a silent failure. **Blocking** if the user can trigger a failure and see nothing.
- Disabled: `.addBtn:disabled` or `.selectRow.disabled`, not a new opacity. **Recommended**

## Accessibility

- Icon-only controls have `aria-label`. **Blocking** if the name was only `title` inside a window (`openAppWindow` strips `title`).
- Tab reaches the new control and focus is visible, or the control is the known select exception. **Recommended** (focus rings are already weak; a new invisible control is still a miss).
- Live errors are not only color on a tree label. **Recommended**
- No claim of WCAG conformance without a check. **Blocking** if the change description claims compliance that was not verified.

## Theme and responsive

- Checked in dark and light if color or borders changed. **Blocking** if only one theme was possible to check and that limit is not stated. If the app could be launched, check both.
- Checked around 900×600. The plot column shrinks; overlays stay on screen. **Recommended**

## Verification limits to state

Say so when any of these are true:

- Only the browser tab was used (no Qt window, no native file dialog).
- Fonts fell back because Google Fonts did not load.
- A plot was not shown, or was shown only with a patched query path.
- A screen reader was not used.

## Duplication check

Search `index.html` for an existing class before adding one. If the new CSS repeats `.item`, `.appWindow`, `.formStack`, or `.novaSelect`, delete the duplicate. **Blocking**
