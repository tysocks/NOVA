# NOVA Complete UI Overhaul Plan

## 1. Redesign thesis

NOVA should feel like an engineering analysis environment, not a collection of database controls surrounding a chart. The redesign should make the user's workflow obvious:

> Connect data → choose signals → define analysis → inspect results → communicate findings

The new interface should combine:

- **Linear's speed and command-oriented navigation**
- **Notion's calm hierarchy and progressive disclosure**
- **Synnax's instrumentation density and technical confidence**
- **NOVA's domain strengths:** multi-source telemetry, derived channels, ranges, masks, synchronized plots, and reusable configurations

The visual character is **quiet precision**: neutral application chrome, clear state, compact controls, and plots that dominate the visual hierarchy.

## 2. Goals and non-goals

### Goals

- Make the first successful plot possible without documentation.
- Reduce the number of places users must inspect to understand the active analysis.
- Make sources, channels, ranges, masks, and plot configuration feel like one coherent workflow.
- Support both quick inspection and complex multi-view analysis.
- Establish a reusable component and token system instead of page-specific CSS.
- Make every important action keyboard accessible.
- Preserve high information density without sacrificing legibility.

### Non-goals

- Do not turn NOVA into a generic dashboard builder.
- Do not hide engineering detail behind oversized cards or mobile-style navigation.
- Do not change data-processing semantics during the visual migration.
- Do not require a framework rewrite before users receive improvements.

## 3. New information architecture

Replace the current row of equally weighted rail tools with four product-level workspaces.

### 3.1 Explore

The place to connect and understand data.

- Sources and catalogs
- Tests/runs
- Channel browser
- Channel metadata and units
- Search, filtering, and favorites
- Data quality and ingestion status

### 3.2 Analyze

The primary plotting workspace.

- Page and view layout
- Active channel set
- Ranges and masks
- Calculated channels
- Plot properties
- Annotations and analysis objects

### 3.3 Review

The place to inspect and communicate results.

- Cursor and measurement tables
- Summary/limits results
- Saved findings and annotations
- Export and copy workflows
- Comparison between tests, ranges, or configurations

### 3.4 Libraries

Reusable system configuration.

- Configurations
- Units
- Range definitions
- Ingestion rules
- Limits
- Database profiles

Global Preferences, project actions, help, and About remain in the application menu. They are not product workspaces.

## 4. Application shell

### 4.1 Left activity bar

A 48 px vertical activity bar contains:

- NOVA/product menu
- Explore
- Analyze
- Review
- Libraries
- Flexible spacer
- Plot/run action
- Command palette

Each destination uses a clear 18 px icon. The active destination has a two-pixel indicator and a restrained selected fill. Tooltips show the destination and shortcut.

### 4.2 Context sidebar

A 264 px resizable sidebar changes with the active workspace. It is for navigation and selection, not detailed configuration.

Examples:

- Explore: source tree and channel browser
- Analyze: pages, views, ranges, and masks
- Review: findings and summaries
- Libraries: library categories and records

Sidebar rows use a consistent structure: twist, icon, primary label, optional metadata, optional status, and a trailing action revealed on hover.

### 4.3 Main workspace

The main workspace is dedicated to plots, tables, library editors, or setup states. Plotting views should occupy the maximum available space.

A compact 40 px workspace header contains:

- Breadcrumb or page/view name
- Current test/source context
- Save state
- View-level actions
- Optional segmented mode control

### 4.4 Inspector

Detailed properties move to a collapsible 288 px right inspector. It reflects the current selection:

- Plot selected → axes, legend, rendering, time reference
- Channel selected → label, unit, frequency, style
- Range selected → bounds, source, display
- Object selected → geometry, stroke, fill, label
- Nothing selected → page/view properties

This removes configuration controls from the navigation sidebar and keeps the workspace model consistent with professional creative and engineering tools.

### 4.5 Bottom status bar

A 24 px optional status bar provides durable operational context:

- Active sources/tests/channels count
- Query or render state
- Visible time span and point count
- Downsampling/detail status
- Backend connection state
- Warnings and errors

Routine state belongs here instead of in transient toasts.

## 5. Core workflow redesign

## 5.1 First-run and empty state

The empty workspace becomes a guided setup surface:

1. Add or choose a source
2. Select tests/runs
3. Add channels
4. Plot

The surface includes an **Open example data** action and remembers completion. Once data exists, the setup becomes a compact checklist rather than occupying the whole canvas.

## 5.2 Source and channel selection

Replace separate, modal-heavy add flows with a persistent browser:

- Source/test scope across the top
- Search and filter field
- Virtualized channel list
- Unit, frequency, type, and availability columns
- Checkbox or explicit Add action
- Selected-channel tray with reorder and remove
- Immediate availability indicators across selected tests

Adding channels should not require closing and reopening a picker for each source.

## 5.3 Plotting

Plot becomes a primary command, not a distant rail icon.

- Persistent **Plot** button in the activity bar and command palette
- `F5` shown in its tooltip
- Dirty-state indicator when selections differ from the rendered plot
- Button label changes to **Update plot** after the first render
- Progress and point-count feedback appear in the status bar
- Errors are attached to the affected source/channel and summarized globally

## 5.4 Pages and views

Pages become first-class tabs above the workspace. Views become tiles within a page.

- Page tabs: rename, duplicate, close, reorder
- Add-view action opens a searchable view gallery
- Tiles expose a minimal header only on hover or focus
- Drag handles and split targets appear during layout editing
- A dedicated Layout mode prevents accidental rearrangement during analysis

## 5.5 Ranges and masks

Ranges and masks become visible analysis layers rather than isolated lists.

- Unified **Analysis layers** panel in the Analyze sidebar
- Color-coded but shape-distinct range and mask rows
- Visibility, lock, rename, and delete actions
- Dragging on the plot can create a range or mask through a small contextual chooser
- Selecting a layer highlights it both in the plot and sidebar
- Reusable definitions live in Libraries; applied instances live in Analyze

## 5.6 Objects and annotations

Use a compact plot tool strip for creation:

- Cursor
- Ruler
- Range
- Datanote
- Text
- Line/arrow
- Shape

Created objects appear in an Outline section in the sidebar. Their detailed properties appear in the right inspector. This follows the creation–navigation–editing separation used by mature creative tools.

## 5.7 Libraries and managers

Replace independent manager dialogs with one full-workspace library experience:

- Categories in the context sidebar
- Searchable record table in the workspace
- Details in the right inspector or a focused editor
- Consistent New, Duplicate, Import, Export, and Delete actions
- Unsaved-change state and validation at field level

Small confirmation dialogs remain appropriate. Complex editing should not happen inside layered modals.

## 6. Visual system

## 6.1 Color

Use three neutral elevation levels and one restrained brand accent.

- Canvas: darkest/brightest base
- Navigation: subtly separated neutral
- Floating/elevated: menu and dialog surface
- Accent: selection, focus, primary action, and links only

Semantic colors remain reserved for success, warning, error, information, and data series. Chrome never competes with plot traces.

The overhaul should introduce semantic token layers:

```text
Primitive → semantic → component
gray-900 → surface-canvas → plot-workspace background
gray-700 → border-subtle → sidebar divider
blue-500 → action-primary → Plot button
```

## 6.2 Typography

- Inter for interface text
- Optional JetBrains Mono or system monospace for timestamps, equations, units, and numerical values
- 13–14 px standard UI text
- 11–12 px metadata
- 16–18 px page titles
- Tabular numerals throughout measurement displays

Use weight and spacing for hierarchy before changing color or size.

## 6.3 Density modes

Support two intentional density settings:

- **Compact:** 26–28 px rows for expert workflows
- **Comfortable:** 32–36 px rows for general use and high-DPI displays

Density changes spacing and target size, not information architecture.

## 6.4 Iconography

Adopt one outline family with a 24 px view box, 1.75 px stroke, round caps, and round joins. Maintain a NOVA-specific extension set for ranges, masks, calculated channels, telemetry tests, and analysis objects.

Icons must be tested at 14, 16, and 18 px. Each icon-only action requires an accessible name and a real tooltip. Domain concepts must not reuse unrelated metaphors such as gears, crop tools, or pie charts.

## 6.5 Data visualization styling

- Reduce plot framing and maximize usable graph area.
- Use subtle grid lines and stronger zero/reference lines.
- Provide a color-blind-safe default trace palette.
- Pair color with dash, marker, or grouping where traces communicate status.
- Standardize hover labels, cursor labels, annotations, legends, and selection regions.
- Allow high-density legend/table modes without covering the plot.

## 7. Interaction model

## 7.1 Command palette

`Ctrl+K` opens a searchable command palette containing:

- Navigation
- Add source/channel/view/range/object
- Plot and export
- Open managers/libraries
- Toggle panels
- Recent projects and configurations
- Actions relevant to the current selection

The palette should show shortcuts and allow fuzzy matching.

## 7.2 Keyboard model

- Global shortcuts work regardless of focused panel, except during text entry.
- Arrow keys navigate lists and trees.
- Enter opens or applies; Space toggles selection/visibility.
- Delete requests deletion of the current selection.
- Escape closes transient surfaces or clears the current tool.
- Shortcuts are discoverable in tooltips, menus, and the command palette.

## 7.3 Context menus

Context menus contain selection-specific actions only. Frequently used actions must also have a visible or keyboard-accessible path. Context menus should not become the sole location for essential features.

## 7.4 Feedback

- Optimistic feedback within 100 ms
- Skeletons for list/table loading
- Inline errors for local failures
- Status bar progress for queries and renders
- Toasts only for background completion or failures that lack a visible owner
- Dirty-state indicators for unrendered selections and unsaved library records

## 8. Component architecture

Create a small first-party component layer before redesigning screens:

- `Button`, `IconButton`, `SplitButton`
- `Tooltip`, `Popover`, `Menu`, `ContextMenu`
- `TextField`, `NumberField`, `Select`, `Checkbox`, `Switch`
- `Tabs`, `SegmentedControl`
- `Tree`, `VirtualList`, `DataTable`
- `SidebarSection`, `InspectorSection`, `PropertyRow`
- `Dialog`, `AlertDialog`, `Drawer`
- `EmptyState`, `InlineMessage`, `Toast`, `Progress`
- `StatusBadge`, `KeyHint`, `Breadcrumb`

Components should be state-driven and use shared tokens. Existing behavior can initially remain in vanilla JavaScript; a framework migration is a separate architectural decision.

## 9. Technical approach

The current single HTML/JavaScript surface is too large for a safe visual overhaul. Split it by responsibility while preserving existing backend contracts.

Suggested front-end structure:

```text
static/
  css/
    tokens.css
    base.css
    components.css
    layout.css
    plot.css
  js/
    app-shell.js
    commands.js
    state/
    components/
    workspaces/
      explore/
      analyze/
      review/
      libraries/
    plot/
    services/
```

Important rules:

- Centralize application state and derived selections.
- Separate rendering, state mutation, persistence, and API access.
- Keep Plotly behind a plot adapter so UI components do not manipulate it directly.
- Add stable component and action identifiers for automated testing.
- Maintain a legacy compatibility layer during migration rather than replacing every workflow at once.

Before choosing React, Vue, or another framework, prototype one workspace using the current runtime constraints. Adopt a framework only if it clearly reduces state and rendering risk.

## 10. Delivery phases

### Phase 0 — Product and workflow audit

Duration: 1–2 weeks

- Inventory every screen, dialog, context menu, shortcut, and persisted state.
- Record the five most common end-to-end workflows.
- Identify expert workflows that cannot regress.
- Capture baseline timings: first plot, channel addition, page creation, and export.
- Build a UI state matrix covering empty, loading, success, warning, and failure.

Deliverable: approved information architecture and workflow maps.

### Phase 1 — Foundations

Duration: 2–3 weeks

- Finalize tokens, typography, icon library, density modes, and focus treatment.
- Build the component preview route.
- Implement primitive components and automated accessibility checks.
- Extract global CSS and shared application-shell code from `index.html`.

Deliverable: tested design-system foundation without changing primary workflows.

### Phase 2 — New shell

Duration: 2–3 weeks

- Implement activity bar, context sidebar, workspace header, inspector, and status bar.
- Add responsive panel collapse and persistence.
- Add command palette and navigation shortcuts.
- Mount existing workflows inside the new shell temporarily.

Deliverable: new navigation and layout with feature parity.

### Phase 3 — Explore workspace

Duration: 3–4 weeks

- Consolidate sources, databases, tests, and channels.
- Implement persistent channel browser and selected-channel tray.
- Add availability, units, frequency, and data-quality indicators.
- Introduce the first-run flow and useful empty states.

Deliverable: dramatically simplified path from launch to first plot.

### Phase 4 — Analyze workspace

Duration: 4–6 weeks

- Rebuild page/view navigation and tile layout editing.
- Introduce the contextual inspector.
- Unify ranges and masks as analysis layers.
- Add plot tool strip and object outline.
- Implement dirty/update plot states and status-bar rendering feedback.

Deliverable: complete modern analysis workflow.

### Phase 5 — Review and Libraries

Duration: 3–5 weeks

- Consolidate summaries, cursors, limits, findings, and export.
- Replace manager dialogs with the Libraries workspace.
- Standardize record editing, validation, and unsaved changes.

Deliverable: full workflow and manager parity.

### Phase 6 — Polish and retirement

Duration: 2–3 weeks

- Remove legacy panels and duplicated CSS.
- Complete keyboard, focus, contrast, and scaling audits.
- Test large datasets, narrow windows, light mode, and high-DPI displays.
- Update documentation and onboarding.
- Measure workflow timings against the baseline.

Deliverable: stable overhaul release candidate.

## 11. Migration strategy

- Use a feature flag for the new shell and each migrated workspace.
- Keep backend APIs stable throughout the redesign.
- Migrate one complete workflow at a time, including loading and error states.
- Read existing local-storage and project formats; write versioned formats with migrations.
- Avoid maintaining two permanent component systems. Legacy surfaces should be explicitly scheduled for removal.
- Release internal or preview builds after Phases 2, 3, and 4.

## 12. Validation plan

### Automated

- Component state and keyboard tests
- Accessibility checks for names, roles, focus order, and contrast
- Screenshot regression tests in dark and light themes
- End-to-end tests for the five core workflows
- Project persistence and migration tests

### Manual

- 100%, 125%, 150%, and 200% display scaling
- 1366 × 768 through ultrawide layouts
- Mouse-only and keyboard-only operation
- Compact and comfortable density
- Empty projects, single-source work, and high-volume multi-test projects
- Long names, missing metadata, partial channel availability, and backend errors

## 13. Success criteria

The overhaul is successful when:

- A new user can plot the example data without documentation in under two minutes.
- An experienced user can update an existing plot with fewer interactions than today.
- The active source, tests, channels, ranges, masks, and page are understandable from one screen.
- All primary actions are keyboard reachable and discoverable.
- Normal text meets WCAG AA contrast and focus is always visible.
- No major workflow depends exclusively on a context menu.
- Every screen has designed empty, loading, error, and disabled states.
- Existing projects and libraries open without manual migration.
- Large-project interaction remains responsive while browsing and configuring data.

## 14. Recommended first release slice

Do not begin by rebuilding every manager. The strongest first slice is:

1. Design tokens and component preview
2. New application shell
3. Explore workspace with unified source/test/channel selection
4. Plot/update action and status feedback
5. Existing plot workspace mounted inside the new shell

This slice changes the product's first impression and most common workflow while leaving advanced analysis logic intact. It provides a realistic foundation for evaluating the new design before committing to the remainder of the overhaul.
