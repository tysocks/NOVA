# NOVA UI Style Guide

## Product character

NOVA is a technical analysis workspace: calm, precise, dense, and fast. The interface should combine Notion's quiet content hierarchy, Linear's crisp interaction states, and Synnax's instrumentation-first clarity without imitating any one product.

Three rules govern the visual system:

1. **Data is the loudest element.** Application chrome recedes; plots, selected channels, warnings, and current values carry the contrast.
2. **Density is deliberate.** Compact controls are welcome, but every state and icon must remain legible at a glance.
3. **Color communicates.** Neutral gray describes structure. Accent and semantic colors indicate selection, status, or data identity—not decoration.

## Layout and hierarchy

- Keep the 44 px navigation rail and resizable 248 px inspector/sidebar as the stable shell.
- Use a 4 px base grid. Preferred spacing steps: 4, 8, 12, 16, 24, and 32 px.
- Use 28 px compact rows for navigation and data lists; use 32 px controls where precision clicking matters.
- Separate regions with a one-pixel divider, not cards or shadows. Reserve shadows for floating menus, dialogs, and tooltips.
- Keep a new plot blank and immediately interactive. Use only a compact plot-type label and ready-to-plot indicator; never block tabs or layout controls with onboarding instructions.
- Preserve user-adjusted sidebar width, pane layout, and the last open tool. Avoid layout movement when states change.

## Color tokens

The existing `--nova-*` variables are the source of truth. Components must not introduce one-off neutral grays.

| Role | Dark | Light | Use |
|---|---:|---:|---|
| Workspace | `#191919` | `#FFFFFF` | Main canvas and plot surround |
| Sidebar | `#202020` | `#F7F6F3` | Navigation and inspectors |
| Elevated | `#2F2F2F` | `#FFFFFF` | Menus and dialogs |
| Primary text | `rgba(255,255,255,.90)` | `rgba(55,53,47,.95)` | Titles, selected labels, values |
| Secondary text | `rgba(255,255,255,.56)` | `rgba(55,53,47,.58)` | Metadata, inactive icons, hints |
| Divider | `rgba(255,255,255,.09)` | `rgba(55,53,47,.09)` | Structural boundaries |
| Hover | `rgba(255,255,255,.055)` | `rgba(55,53,47,.06)` | Pointer hover only |
| Selected | `rgba(255,255,255,.11)` | `rgba(55,53,47,.10)` | Persistent selection |

Semantic colors must pass 3:1 contrast for non-text UI and should always be paired with an icon, shape, or label:

- Success/healthy: teal or green
- Attention/partial: amber
- Error/invalid: red
- Informational/unit metadata: blue
- Calculated/special processing: violet

Do not use file-type color as the only identifier. CSV, TDMS, database, and folder types must retain distinct silhouettes.

## Typography

- Default UI: Inter, 14 px, weight 400.
- Section title: 11–12 px, weight 600.
- List label: 13–14 px, weight 400; selected items may use 500.
- Metadata: 11–12 px, weight 400.
- Numeric telemetry: use tabular numerals (`font-variant-numeric: tabular-nums`).
- Avoid all caps except short status tags. Avoid body text below 11 px.
- Use sentence case for every control and menu item.

## Surfaces and controls

- Corners: 4 px for rows/fields, 6 px for compact buttons, 8 px for menus/dialogs, 10 px only for large plot panes.
- Inputs use a one-pixel neutral border. Focus uses a visible two-pixel ring; it must not rely on a subtle border-color change alone.
- Primary actions may use a filled accent treatment. Secondary actions stay neutral. Destructive actions become red only when the action is available or hovered.
- Icon-only controls require a tooltip and accessible name. If an action is uncommon or irreversible, include a text label in menus/dialogs.
- Hover, selected, pressed, focus, disabled, loading, warning, and error states must be visually distinct.

## Icon system

Use one outline family with these constraints:

- 24 × 24 view box, rendered at 17 px in the rail and 14–16 px in lists.
- 1.75 px stroke, round caps and joins.
- Avoid mixed filled and outlined icons in the same control group. Small filled shapes are acceptable only for an action glyph such as Play.
- Prefer established metaphors over abstract geometry. Test every icon at its rendered size, without its tooltip.
- Pair specialized NOVA concepts with domain-specific silhouettes rather than generic settings symbols.

### Rail vocabulary

| Destination/action | Icon | Reason |
|---|---|---|
| Main menu | Three horizontal lines | Universal application menu |
| Sources | Stacked server/data trays | Data origins and catalogs |
| Channels | Waveform | Measured signal |
| Masks | Funnel | Include/exclude filtering |
| Ranges | Bounded interval with internal markers | A selected span on an axis |
| Objects | Layers | Plot overlays and annotations |
| Options | Sliders | Properties of the focused plot |
| Pages | Stacked document/layout | Multiple saved layouts |
| Plot | Play in a circle | Execute/render the current selection |

Do not use a gear for plot Options; reserve the gear for global Preferences. Do not use a pie/timer for Ranges. Do not use crop/intersection for Masks.

## Motion and feedback

- Hover/selection transitions: 80–120 ms. Dialog and menu transitions: at most 160 ms.
- Never animate plots or layout merely for decoration.
- A click that starts work should acknowledge within 100 ms. For longer operations, show progress in place and keep the status message specific.
- Toasts are for background completion and errors, not routine navigation.

## Accessibility

- Minimum pointer target: 28 × 28 px for dense desktop controls; prefer 32 × 32 px in the rail.
- Every interactive element must be keyboard reachable and have a visible focus state.
- Maintain at least 4.5:1 contrast for normal text and 3:1 for large text and UI graphics.
- Preserve zoom and system font scaling. Truncation requires a tooltip containing the full value.
- Use `aria-current` for the active tool/page and `aria-pressed` for toggles where appropriate.

## Current UI review

### What already works

- The rail/sidebar/workspace shell is appropriately restrained and closely matches the desired product references.
- The 44 px rail and compact list rows support high information density without turning the UI into a dashboard of cards.
- Dark and light modes share semantic variables, and floating surfaces are visually separated from the workspace.
- Source trees and tabs use familiar desktop interaction patterns.

### Recommended changes, in priority order

1. **Keep empty plots unobtrusive.** Show the plot type and a low-contrast ready-to-plot indicator without instructions, overlays, or controls that block tabs and layout editing.
2. **Strengthen selection and focus hierarchy.** Keep the neutral selected fill, but add the slim active rail marker and a clearly visible keyboard focus ring. Focus and selection must not look identical.
3. **Clarify rail semantics.** Use the vocabulary above consistently. The current icon update addresses Masks, Ranges, Options, Pages, and Plot.
4. **Surface labels on demand.** Show a compact tooltip after 300–500 ms with the label and shortcut, e.g. `Plot  F5`. Titles alone are inconsistent across embedded browser engines.
5. **Improve sidebar scanning.** Keep file and folder icons at 14 px, align twists/icons/labels to a shared column, and add type/status metadata only when it changes a decision.
6. **Separate local plot options from global preferences.** Options should always mean the focused plot. Preferences should live only in the main menu and retain the gear metaphor.
7. **Reduce oversized dead space in headers.** Keep toolbar headers to 36–40 px and anchor actions to the right with stable ordering: refresh, import/special action, add.
8. **Standardize dialog actions.** Use text labels for uncommon actions and icon-only buttons only for Save/Apply/Close when the dialog already establishes context.
9. **Add semantic loading states.** Replace generic “Ready”/“Rendering” where possible with the active operation and object count, while avoiding persistent toast noise.
10. **Create a component preview page.** Maintain one internal route containing tokens, buttons, fields, rows, icons, menus, status colors, and focus states in both themes.

## Review checklist

Before merging a UI change, verify:

- The element uses a token instead of a new neutral color.
- Its meaning is clear at 100% scale and at its actual rendered size.
- Hover, focus, selected, disabled, loading, and error states are covered.
- The control works by keyboard and has an accessible name.
- Light and dark themes were checked.
- Empty, long-label, high-density, and narrow-sidebar cases were checked.
- No data color is reused as decorative chrome.

### Visual regression workflow

The component preview at `/ui-preview` is the canonical visual baseline for shared chrome. It uses the same token and overhaul stylesheets as the production shell.

- Run the pixel comparison with `NOVA_RUN_VISUAL_TESTS=1 python -m pytest backend/tests/test_ui_visual_regression.py -q`.
- After reviewing an intentional visual change, update the baseline with `python backend/tests/visual/ui_preview_regression.py --update`.
- Failed comparisons write the actual capture and an amplified diff to `.visual-artifacts/`.
