# Typography

**Source:** `body` and component rules in `backend/app/static/index.html`; `FONT_OPTIONS`, `DEFAULT_PREFS`, `applyPreferences`.  
**Rendered:** 2026-12-26, backend-only. Google Fonts (`Inter`, `DM Sans`) were blocked. Text used the fallback stack and still looked like a neutral sans. Do not assume Inter metrics in that environment.

## Families

The document loads:

```text
DM Sans (opsz 9–40, weights 400, 500, 600)
Inter (weights 400, 500, 600)
```

from Google Fonts. `body` uses:

```text
var(--nova-font-family, "Inter", system-ui, -apple-system, "Segoe UI", sans-serif)
```

Preferences → Font & Text sets `--nova-font-family` from `FONT_OPTIONS`:

| Id | Label | Stack |
| --- | --- | --- |
| `inter` (default) | Inter | `"Inter", system-ui, -apple-system, "Segoe UI", sans-serif` |
| `dmsans` | DM Sans | `"DM Sans", "Inter", system-ui, -apple-system, "Segoe UI", sans-serif` |
| `misans` | MiSans / System | `"MiSans", "Segoe UI", "Microsoft YaHei UI", Arial, sans-serif` |
| `segoe` | Segoe UI | `"Segoe UI", "Microsoft YaHei UI", Arial, sans-serif` |
| `arial` | Arial | `Arial, Helvetica, sans-serif` |
| `mono` | Monospace | `Consolas, "Courier New", ui-monospace, monospace` |
| `consolas` | Consolas | `Consolas, "Courier New", monospace` |

The choice applies to the whole UI, including shortcut badges. There is no separate code face for formulas or tables unless the user picks Monospace or Consolas as the UI font.

`body` also sets `-webkit-font-smoothing: antialiased` and `letter-spacing: -0.003em`.

## Base size and weight

| Item | Value |
| --- | --- |
| Root size | `--nova-base-font-size`, default **14px**, Preferences **10–24** |
| Body | `1rem` (the preference size), weight 400 |
| Weights in the CSS | 400 regular, 500 medium, 600 semibold, 700 only on summary status cells |

Because the root font size changes, a rule in `rem` scales with Preferences. A rule in `px` does not. Plot axis fonts are px (`axisTitleSize` 11, `axisTickSize` 10) and do not follow the UI preference.

## Scale in use

Established sizes, at the default 14px root. `rem` values scale; `px` values do not.

| Role | Rule | At 14px | Where |
| --- | --- | --- | --- |
| Form name | `.formNameInput` `1.5rem` / 600 / `-0.02em` | 21px | Create and edit names |
| Manager row title | `.dbManagerRow .itemPrimary` `1.2rem` / 500 | ~16.8px | Database and unit rows |
| Section title in a window | `.prefsPanelTitle` `1.05rem` / 600 | ~14.7px | Preferences panels |
| Body and list primary | `1rem` | 14px | `.itemPrimary`, `.selectRow .itemPrimary` |
| Menu item | `0.875rem` | 12.25px | `.menuAction`, `.contextItem`, `.miniMenuItem` |
| Preferences control label | `.prefsRowLabel` `0.875rem` / 500 | 12.25px | Settings rows |
| Sidebar section header | `.toolbarSectionHeader h3` `0.78rem` / 600 / `-0.01em` | ~10.9px | Sources, Channels, … |
| Panel header (legacy) | `.panelHeader h3` `0.75rem` / 500 | 10.5px | Older panel chrome |
| Plot tab, stub label | `0.75rem` / 500 | 10.5px | `.plotTab` |
| Field label | `label`, `.formField > label` `0.72rem` / 500 | ~10px | Forms, property captions |
| Group header | `.optSectionHeader h4`, `.objCategoryHeader h4` `0.72rem` / 600, uppercase, `letter-spacing: 0.03em` | ~10px | Options groups, object categories |
| Preferences group label | `.prefsGroupTitle` `0.68rem` / 600, uppercase, `0.06em` | ~9.5px | COLOR MODE, and similar |
| Meta, empty hint | `.itemMeta` `0.72rem`; `.empty` `0.85rem`; `.toolbarPlaceholder` `0.8rem` | ~10–12px | Secondary lines |
| Toast | `#statusToast` `0.8rem` | ~11px | Status |
| Table | `table` `0.8rem`; `th` `0.72rem` / 500 | ~11px / 10px | Preview drawer, generic tables |
| Summary table | `.summaryResultTable` `0.85rem`; header 600 | ~12px | Summary view |
| Badge | `.objTypeBadge` `0.65rem`, uppercase | ~9px | Object type |

A rendered pass on 2026-12-26 reported File menu items near 12.25px and context-menu items near 14px. The stylesheet declares both at `0.875rem`. Treat that measurement gap as **unverified** until it is remeasured; do not “fix” one menu to match the other on that report alone.

Sidebar rows (`.itemPrimary`, `.selectRow .itemPrimary`) are `1rem` while their section header is `0.78rem`. That contrast is established: small header, body-size row.

## Hierarchy to follow

1. **Window or form name** — `.formNameInput` or `.modalTitle` (`0.95rem` / 600, or `0.85rem` on compact source and ingest windows).
2. **Section header in the sidebar** — `.toolbarSectionHeader h3`. Do not set a sidebar title in `1rem`.
3. **Group label** — uppercase `0.72rem` / 600, color `--nova-text-dim`.
4. **Row title** — `1rem`, weight 400, weight 500 when `.active`.
5. **Label above a field** — `0.72rem`, `--nova-text-dim`, weight 500. Not uppercase, except the group labels above.
6. **Hint and meta** — `--nova-text-dim`, about `0.72rem`–`0.8rem`.
7. **Error hint** — `.formFieldHint` and `.reqMark`, color `#eb5757`, about `0.7rem`.

Preferences uses a different, still established, scale: panel title `1.05rem`, description `0.78rem`, row label `0.875rem`, hint `0.75rem`, group kicker uppercase `0.68rem`.

## Line height and letter spacing

- Body: browser default on `1rem`, plus tracking `-0.003em`.
- Form name: `line-height: 1.25`, tracking `-0.02em`.
- List primary: `line-height: 1.2`.
- Placeholders and toasts: about `1.4`–`1.45`.
- Group labels: positive tracking `0.03em` or `0.06em`. Do not apply that tracking to row titles.

## Truncation

Established pattern: `white-space: nowrap; overflow: hidden; text-overflow: ellipsis; min-width: 0` on `.itemPrimary`, `.objLabel`, `.plotTab`, `.dbTagChip`, legend labels (`.plotLegendLabel` max `min(36ch, 100%)`).

Sidebar channel names truncate inside the 248px column. Do not wrap list rows; the row height is fixed at 27px.

`.item > .itemMeta { display: none }` hides the second line on compact rows. `.itemRow .itemMeta` shows it, indented. Use `.item` for a single-line explorer row and `.itemRow` only when a meta line is part of that pattern (ranges).

## Numeric and monospace

- `.prefsAboutValue` uses `font-variant-numeric: tabular-nums`.
- Summary status cells use weight 700 and `letter-spacing: 0.04em`.
- No table uses `font-variant-numeric` globally. Plot ticks are Plotly’s font, colored by `plotInk()`.
- Formulas are plain `<input>` / text, inheriting the UI font. `.objPropTextarea` sets `font-family: inherit`.

## Plot text

Not the UI scale:

- Axis title default 11px, tick 10px (`DEFAULT_APPEARANCE`).
- Overlay labels often 9–11px (`PlotAnalysisTools`, `LABEL_FONT`).
- HTML legend (`.plotLegendList`) defaults to 14px via `--legend-font-size`, with icon and gap variables set in JS.

## What not to do

- Do not set a new sidebar label in px that ignores the preference size unless you are matching a control that is already px (plot tabs, axis ticks).
- Do not introduce a third weight.
- Do not uppercase row titles. Uppercase is only for group kickers (`.optSectionHeader h4`, `.objCategoryHeader h4`, `.prefsGroupTitle`, shortcut table headers).
