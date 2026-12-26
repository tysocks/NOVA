# Design tokens

**Source of truth:** the `:root` and `html.light-mode` blocks in `backend/app/static/index.html`, then `applyPreferences` / `applyAppearance`.  
**Established:** the custom properties below. Anything else is a hardcoded value. Prefer the variables.

There is no token file and no build step. New chrome colors go on `:root` and `html.light-mode` together, then are referenced as `var(--name)`.

## Color

| Token | Dark (`:root`) | Light (`html.light-mode`) | Role |
| --- | --- | --- | --- |
| `--nova-ui-bg` | `#202020` | `#ffffff` | App chrome background. Dark mode also written by `applyAppearance` from `appearance.uiBg`. |
| `--nova-sidebar-bg` | `#202020` | `#f7f6f3` | Rail and toolbar. Light sidebar is warm gray, not pure white. |
| `--nova-view-bg` | `#191919` | `#ffffff` | Plot workspace and plot panes. |
| `--nova-surface` | `#252525` | `#ffffff` | Declared. Rarely used by components; windows use `--nova-elevated`. |
| `--nova-elevated` | `#2f2f2f` | `#ffffff` | Menus, windows, toast, custom selects, preview drawer. |
| `--nova-input-bg` | `#2f2f2f` | `#ffffff` | Text fields and bordered selects. |
| `--nova-text` | `rgba(255,255,255,0.9)` | `rgba(55,53,47,0.95)` | Primary text. |
| `--nova-text-dim` | `rgba(255,255,255,0.44)` | `rgba(55,53,47,0.5)` | Secondary text, idle icons, labels, placeholders. |
| `--nova-divider` | `rgba(255,255,255,0.09)` | `rgba(55,53,47,0.09)` | Hairline borders and separators. |
| `--nova-line` | `rgba(255,255,255,0.16)` | `rgba(55,53,47,0.16)` | Stronger border, focus border, drop target. |
| `--nova-hover` | `rgba(255,255,255,0.055)` | `rgba(55,53,47,0.06)` | Hover fill. Also `--nova-btn-bg` in dark mode. |
| `--nova-active` | `rgba(255,255,255,0.11)` | `rgba(55,53,47,0.1)` | Selected row, active rail button, active nav item. |
| `--nova-btn-bg` | `rgba(255,255,255,0.055)` | `rgba(55,53,47,0.06)` | Default `button` fill. |
| `--nova-accent` | `#6f6f6f` | `#787774` | Gray accent. Checked menu color, theme-card border, shortcut recording outline. Not a blue primary. |
| `--nova-shadow` | `0 14px 40px rgba(0,0,0,0.45), 0 0 0 1px rgba(255,255,255,0.06)` | `0 14px 40px rgba(15,15,15,0.12), 0 0 0 1px rgba(55,53,47,0.08)` | Menus, windows, toast, tooltips. |

`color-scheme` follows the theme (`dark` on `:root`, `light` on `html.light-mode`, also set in `applyPreferences`).

There is **no** primary, secondary, success, warning, or danger token. Do not invent `--nova-primary`.

### How theme is applied

`applyPreferences` toggles `html.light-mode` and sets `--nova-base-font-size` and `--nova-font-family`.

`applyAppearance` in dark mode writes `--nova-ui-bg`, `--nova-sidebar-bg`, `--nova-view-bg`, and `--nova-accent` from the `appearance` object (`DEFAULT_APPEARANCE`). In light mode it removes those inline overrides so the `html.light-mode` values win.

`chromeViewBg`, `chromeUiBg`, `chromeSidebarBg`, `chromeAccent`, and `plotInk()` supply plot-layout colors. Plot ink is not a CSS variable. Dark ink is white at low opacity; light ink is near-black. See `plotInk()` in `index.html`.

### Series and plot themes

`DEFAULT_APPEARANCE.plotColors` (theme `default`):

`#2383e2, #eb5757, #0f7b6c, #d9730d, #9065b0, #e16259, #2eafb6, #cb912f, #337ea9, #9f6b53`

`PLOT_THEMES` also defines `viridis`, `thermal`, `plasma`, `cividis`, `turbo`, `magma`, `inferno`, `rainbow`, `pastel_high_contrast`, and `custom`. These color traces, not chrome. Default line width is `1.6`.

### Semantic colors (hardcoded, not tokens)

Use the existing class when you are on that surface. Do not copy the hex into a new component; if a new status is required, add a token and both themes.

| Use | Dark | Light difference | Class |
| --- | --- | --- | --- |
| Error text, required mark, tree error, schema probe | `#eb5757` | same text; toast background becomes `rgba(255,240,240,0.98)` | `#statusToast.error`, `.reqMark`, `.formFieldHint`, `.tree-error`, `.probe-schema` |
| Error toast surface | text `#eb5757`, border `rgba(235,87,87,0.4)`, fill `rgba(48,28,28,0.96)` | light pink fill | `#statusToast.error` |
| Time-index probe | `#d97706` | `#b45309` | `.treeRow.probe-time` |
| Units probe | `#60a5fa` | `#3b82f6` | `.treeRow.probe-units` |
| Probe icons | ok `#5eead4`, partial `#fcd34d`, missing `#fb7185`, n/a `#737373` | no light override found | `.probeFlagIcon.*` |
| CSV / TDMS file icons | `#22c55e` / `#d97706` | file icon `#ffffff` becomes `#1f1f1f` | `.treeIcon.icon-*` |
| Range marker | border and dot `#3b82f6` | no light override found | `.rangeColorMarker`, `.rangeListMarker` |
| Summary value text | ok `#4dab9a`, warn `#d4a017`, fail/high `#e36b6b`, error `#c44dff`, low `#5b8def` | no light override found | `.summaryOk` and siblings |
| Summary status cell fill | ok `#1f6f5b`, warn `#b45309`, fail `#b91c1c`, error `#7e22ce` | no light override found | `.summaryStatusCell` |

Overlay guides use pale yellow `#eae7a8` (`PlotAnalysisTools`). That is plot ink, not chrome.

**Current implementation:** many of these colors ignore light mode. A new status color must define both themes.

### Interaction colors that are not tokens

- Input focus ring (dark): `box-shadow: 0 0 0 2px rgba(255,255,255,0.06)` plus border `--nova-line`.
- Input focus ring (light): `0 0 0 2px rgba(55,53,47,0.08)`.
- Selects and `.novaSelect` intentionally have **no** focus ring (`box-shadow: none`), to avoid a geometry jump in Qt WebEngine.
- Modal backdrop, when used: `rgba(15,15,15,0.55)`.
- Primary-looking save / apply fill: `rgba(255,255,255,0.12)`, hover `0.18`; light mode `rgba(55,53,47,0.08)` / `0.14`. Classes: `.modalActions #modalSaveBtn`, `.iconActionBtn`.
- Plot drop target: white or ink at about 8% fill and 22% outline.
- Zoom marquee: `rgba(255,255,255,0.12)` fill, `rgba(255,255,255,0.35)` border. No light override found.

## Type size token

| Token | Default | Range | Set by |
| --- | --- | --- | --- |
| `--nova-base-font-size` | `14px` | Preferences clamps 10–24 | `applyPreferences` |
| `--nova-font-family` | Inter stack | `FONT_OPTIONS` | `applyPreferences` at runtime. Not declared on `:root`. |

`html { font-size: var(--nova-base-font-size); }` so `rem` follows the preference. See `TYPOGRAPHY.md`.

## Radii

| Token | Value | Typical use |
| --- | --- | --- |
| `--nova-radius-xs` | `4px` | Rows, small buttons, inputs that use the token |
| `--nova-radius-sm` | `6px` | Rail buttons (also hardcoded `6px`), tool HUD, theme preview |
| `--nova-radius-md` | `8px` | Menus, toast, tag picker, theme cards |
| `--nova-radius-lg` | `10px` | Windows, centered modal, plot pane |

**Current implementation:** many controls hardcode `border-radius: 4px` instead of `--nova-radius-xs`. Match the surrounding control. New shared chrome should use the token.

## Border width

Default chrome border is `1px solid var(--nova-divider)`. Active plot pane uses `1px` in `--nova-line`-like white/ink. Range markers use `1.5px` and `2px`. Do not invent a 2px chrome border.

## Shadow

One elevation: `--nova-shadow`. Used by `.menuDropdown`, `.contextMenu`, `.appWindow`, `.modal`, `#statusToast`, `.novaSelectMenu`, `.dbTagPicker`, `.iconPickerPopover`, `#probeFlagTipFloat`, `.nova-tool-hud`. Flat surfaces (sidebar, plot, list rows) have no shadow.

## Space (no spacing tokens)

There is no spacing scale. Repeated values:

| Px | Use |
| --- | --- |
| 1 | List gap, dividers |
| 2 | Rail gap, menu padding tweaks |
| 4 | Tight gap, small radius controls, resizer hit area |
| 6 | Header gap, menu item vertical padding, form field gap |
| 8 | Row horizontal padding, menu item horizontal padding |
| 10 | Section header, toast padding, form side padding |
| 12 | Window header, form row gap, toast offset from the corner |
| 14 | Form stack gap, rail inset of the toast (`right/bottom: 14px`) |
| 16 | Form stack padding, name row |
| 18–22 | Preferences panel padding and group gaps |

Sidebar list row height is **27px**. Bordered inputs and `.novaSelect` are **34px** tall. Property-table controls are **30px** and borderless.

## Dimensions

| Element | Size |
| --- | --- |
| Rail | `44px` wide, button `32×32`, icon `16×16` |
| Toolbar body | default `248px`, drag `180–520px` (`initSidebarResize`) |
| Sidebar collapsed | rail only, about `45px` including the border |
| Section header button `.addBtn` | `22×22`, svg `12×12` |
| `.iconBtn` | `24×24` |
| `.iconActionBtn` (save / apply) | `32×32`, svg `15×15` |
| Plot tab | min height `26px`, tab text `0.75rem`, max width `200px` |
| Plot splitter | `4px` |
| Window resize grip | `14×14` |
| Preferences window | `820×560` |
| Default manager window | `520×560` |
| Channel picker window | `960×560` |

`APP_WINDOW_SIZES` in `index.html` is the size table (`modalExport` 360×280, `modalIngest` 598×720, `modalMask` 360×500, and the rest).

## Icons

Inline SVG only. No icon font and no sprite sheet. Sizes in use: 10, 12, 14, 15, 16, 32 (trace style preview). Color is `currentColor`. A few header actions are text glyphs (`+`, `↻`, `×`) rather than SVG. **Current implementation**, not a second system: new header actions should be 12px SVG inside `.addBtn` with an `aria-label`.

## Motion

Almost no motion. Established durations:

| What | Duration |
| --- | --- |
| `#statusToast` opacity and translate | `0.28s ease` (JS also waits ~2s success, ~4s error) |
| Cursor copy button, summary add-row | `0.12s` opacity |
| Tag remove button | `0.15s`, delay `0.5s` on hover |
| Theme card border/background | `120ms` |

No `@media (prefers-reduced-motion)` rule exists. Do not add decorative animation.

## Z-index

Low to high, from the stylesheet:

| Layer | z-index |
| --- | --- |
| Plot tabs, summary sticky head, ingest busy label | 1–2 |
| Rail, plot splitter | 2–3 |
| Sidebar resizer | 5 |
| Zoom marquee, tool HUD | 8–9 |
| Plot drop layer | 20 |
| Preview drawer `.drawer` | 40 |
| Edit overlay preview / hit layer | 46 / 50 |
| Centered modal `.modalBackdrop` | 60 |
| Toast `#statusToast` | 80 |
| Window layer `#appWindowLayer` / `.appWindow` | 110 / 111 |
| Context menu, mini menu | 200 |
| File menu `.menuDropdown` | 220 |
| Tag picker `.dbTagPicker` | 260 |
| Custom select menu `.novaSelectMenu` | 400 |
| Probe tooltip `#probeFlagTipFloat` | 5000 |
| Icon picker `.iconPickerPopover` | 10050 |

New overlays must pick a layer that matches their role (menu vs window vs tooltip). Do not jump to 10050 for a normal menu.

## Breakpoints

None. No `@media` rules. The shell is a flex row. Narrow windows shrink `.main`. Sidebar width stays at the user’s drag width. Windows reposition to stay on screen (`fitAppWindowInViewport`) but do not reflow into a phone layout.

**Rendered, 2026-12-26:** 900×600 and 600×400 kept the rail and the 248px toolbar; the plot area shrank. Preferences stayed 820×560 and moved toward the origin.

## Hardcoded values that fight the system

- Status, probe, summary, and range colors above.
- Save-button fills (`0.12` / `0.18`) instead of a token.
- `--nova-panel-bg` is referenced by `.summaryMetricCard` and is **not defined**. It falls back to transparent.
- `--nova-font-family` is only set in JS. Before `applyPreferences` runs, the body uses the fallback quoted in `font-family`.
- `appearance.uiBg` / `viewBg` / `accent` can override the dark tokens per user. Light mode ignores those overrides.
- Plotly layout colors are JS strings, not CSS variables. Changing a token does not recolor an existing plot until `applyAppearance` refreshes hosts.

Agents should use the variables for chrome. They should not add a new raw hex for a background, border, text color, or radius when a token exists.
