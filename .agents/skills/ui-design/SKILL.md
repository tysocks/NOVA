---
name: ui-design
description: >-
  Apply NOVA's existing visual and interaction conventions. Use when changing
  the UI look, layout, components, forms, plot chrome, theme, or accessibility.
  Do not use it as a map of features or navigation; that map is the feature tree.
---

# NOVA UI design

Project-level visual and interaction skill for NOVA. It documents the UI that already ships. It does not approve a redesign, and it does not replace the feature tree.

**Last verification date:** 2026-12-26  
**Last verified Git commit:** `1964d6c1514ef8d5d9b067820da630f6a94d7d68`

Source of the visual system: the `<style>` block and markup in `backend/app/static/index.html`, plus runtime theme code in the same file (`applyPreferences`, `applyAppearance`, `FONT_OPTIONS`, `DEFAULT_APPEARANCE`). `backend/app/static/js/nova-v3.js` has no UI chrome.

## Authority

| Question | Load |
| --- | --- |
| Which page, rail, dialog, or plot view exists, and which feature owns it? | `.agents/skills/feature-tree/` (`references/UI_ARCHITECTURE.md`, `references/FEATURE_TREE.md`) |
| How should it look, space, type, and behave? | This skill |
| What does the code do right now? | `backend/app/static/index.html` |

If these docs disagree with the source, trust the source and update the docs. Do not copy the feature-tree shell, navigation, or view registry into this skill.

## Status labels

Use these words and do not collapse them:

- **Established.** Repeated in source and seen in the rendered UI, or set by Preferences / CSS variables that the app actually applies.
- **Current implementation.** Present in the product, including inconsistencies. Reuse it on the same surface. Do not spread it to a new surface just because it exists.
- **Unverified.** Seen in source only, or seen under a limited inspection (browser tab, no Qt window, fonts blocked, plot path shimmed).
- **Proposed.** A possible improvement. Not an approved requirement until a design change is recorded in `CHANGELOG.md`.

## When to use

Load this skill before changing visual design, layout, shared controls, forms, plot chrome, empty/error/loading states, theme, or keyboard focus.

Do not load every reference. Load only what the task touches.

## Progressive disclosure

1. Read this file.
2. Identify affected feature IDs in the feature tree. Do not invent a second hierarchy.
3. Load the references that match the task:

| Task | Load |
| --- | --- |
| Judge density, color, or whether a new pattern is justified | `references/DESIGN_PRINCIPLES.md` |
| Pick a color, space, radius, shadow, or z-index | `references/DESIGN_TOKENS.md` |
| Set type size, weight, or truncation | `references/TYPOGRAPHY.md` |
| Place something in the shell, a window, or the mosaic | `references/LAYOUT_SYSTEM.md` |
| Reuse a button, list, form, menu, table, or window | `references/COMPONENT_LIBRARY.md` |
| Match a manager, picker, settings, or plot workspace | `references/PAGE_PATTERNS.md` |
| Match click, keyboard, toast, drag, or destructive behavior | `references/INTERACTION_PATTERNS.md` |
| Check keyboard, names, contrast, or dialog behavior | `references/ACCESSIBILITY.md` |
| Review a UI change | `references/UI_REVIEW_CHECKLIST.md` |
| See a short reuse example | `examples/` |

## Operating instructions

### Before changes

1. Consult the feature tree and name the affected feature IDs, pages, and components.
2. Read the principles and the references for those surfaces.
3. Find an existing component or pattern to reuse. NOVA has no component framework and no second UI kit.
4. Decide whether the change introduces a new visual pattern. A new pattern needs a reason. Record it in `CHANGELOG.md` if it is significant.
5. Use existing tokens. Do not add a one-off hex color, radius, or font size when a token or an existing class already covers the case.

### During implementation

- Keep the shell: 44px rail, collapsible toolbar body, resizer, plot workspace. New analytical UI belongs in that shell or in an `openAppWindow` window, not in a new page router.
- Reuse classes: `.railBtn`, `.addBtn`, `.item` / `.selectRow`, `.formStack`, `.formNameInput`, `.novaSelect`, `.appWindow`, `.contextMenu`, `.menuDropdown`, `#statusToast`.
- Keep hierarchy, spacing, and type from the references. Sidebar chrome is compact; form names are large; body text is the preference font size (default 14px).
- Follow the interaction conventions: one toast, native `confirm` for destructive resets and deletes, click / Ctrl-click / Shift-click in lists, Esc closes menus and custom selects (not floating windows, today).
- Implement loading, empty, error, and disabled states with the existing mechanisms (`setStatus`, `.empty`, `.toolbarPlaceholder`, `button.disabled` / `.selectRow.disabled`).
- Keep accessible names on icon-only controls (`aria-label` or visible text). Do not claim a new control is accessible because a nearby control is.
- Do not add a CSS framework, a component library, a second icon set, or a second theme mechanism.
- Do not treat an inconsistency as the standard for new work. Match the surface you are editing. If two surfaces disagree, say so in the change notes.

### After implementation

1. Inspect the rendered UI when you can launch the app (`python -m uvicorn app.main:app` from `backend/`, or the desktop app). Compare the change with the pattern it claims to follow.
2. Check dark and light (`html.light-mode`) if the change uses color.
3. Check a narrower window (about 900×600). There are no CSS breakpoints; the shell only shrinks the plot area.
4. Check hover, active, disabled, empty, error, and keyboard focus for the controls you touched.
5. Run the tests that cover the behavior you changed. Most UI chrome has no automated test.
6. Update this skill in the same pull request when an approved convention changes. Do not rewrite the standard to match a one-off inconsistency.
7. Update the feature tree, not this skill, when the change adds or moves a feature, route, or window.
8. State what you could not verify (Qt window, native dialogs, Google Fonts, a plotted series).

## Maintenance

Update this skill when an approved visual or interaction convention changes. Significant design changes are recorded in `CHANGELOG.md` with a date.

Do not redefine a standard so that an inconsistent implementation becomes the rule. Classify the finding first: approved requirement, current implementation, proposed improvement, or approved change.

Application structure (new rail item, new view type, new manager, new API the UI calls) belongs in `.agents/skills/feature-tree/`, including `references/UI_ARCHITECTURE.md`.

## What this skill is not

- Not a redesign proposal. Proposed items in the references are explicitly marked.
- Not permission to restyle the app while fixing a bug.
- Not a duplicate of the feature tree. Hierarchy and navigation stay there.
- Not evidence of WCAG conformance. Accessibility notes record what the code does and what inspection showed.
