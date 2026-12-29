---
name: design-principles
description: Capture durable decision rules the project already uses from code, history, and human overrides. Use when starting a project, after repeated human overrides, when the agent keeps asking which pattern to use, when reviewing architecture decisions, or when the user says update our principles.
---

# Design principles

Principles decide how. Goals decide whether it worked. Empirical research tests a new ask against both, cheapest falsifying evidence first.

Humans stay in the loop while principles and goals are being built and evaluated. Once those documents are solid and evaluated, agents can make most decisions.

This skill never invents principles that are not present in the project. Surface gaps instead.

Closed loop:

- `.agents/skills/project-goals/SKILL.md` records measurable success criteria.
- `.agents/skills/empirical-research/SKILL.md` loads `PRINCIPLES.md` as input and tests asks against it.
- Every human override is a candidate for a new or refined principle. After the same override repeats, run this skill again.

## When to use

Load this skill when starting a project, after repeated human overrides, when the agent keeps asking which pattern to use, when reviewing architecture decisions, or when the user says update our principles.

Do not use this skill to restyle the UI. Visual conventions live in `.agents/skills/ui-design/`. Architecture maps live in `.agents/skills/feature-tree/`.

## Locate the canonical file

1. Look for `PRINCIPLES.md` at the repo root.
2. If that file is missing, look for `docs/PRINCIPLES.md`.
3. If both are missing, say so. Do not write either file yet.

A missing or thin `PRINCIPLES.md` is a gap. Empirical research can still gather facts. It cannot produce a full verdict until a human confirms principles.

## What a principle is

A principle is one clear sentence plus an optional one-line example from the real codebase or a past decision.

Principles are short, durable, and decision-oriented. They discriminate among real options. They are not slogans.

Label every supporting claim as measured, inferred, or unknown. Prefer observable, agent-checkable evidence. Name concrete files and measured numbers.

## Extract, do not invent

Extract only rules that already show up in:

- source code and shipped defaults
- tests that lock a behavior
- README, AGENTS.md, and other project docs
- git history and pull-request decisions
- repeated human overrides of agent choices

Do not invent aspirational principles. Do not copy a visual-design note into project principles unless the same rule already governs non-UI decisions.

If the evidence is thin, write that the principle is unknown. Do not fill the gap with a guess.

## Author or update

When `PRINCIPLES.md` is missing, thin, or due for revision:

1. Propose candidate principles from the evidence above.
2. Show the repo evidence for each candidate, with file paths or commit subjects.
3. Wait for human confirmation before writing `PRINCIPLES.md` or `docs/PRINCIPLES.md`.

Do not commit an unconfirmed principles file. A draft may live outside the repo as a proposal labeled not yet confirmed. The canonical file is written only after a human confirms it.

## Apply

When a decision uses a principle, name the specific principle that changed the decision. Cite the line in `PRINCIPLES.md`.

If no confirmed principle covers the choice, say so and ask. Do not invent a principle in the moment.

Pass the confirmed file to empirical-research. Do not treat this skill as a substitute for measuring whether a change met a goal.

## Anti-patterns

Reject or rewrite a candidate that is:

- too vague to discriminate
- a mere restatement of write clean code
- a temporary tech choice treated as eternal law
- an aspiration with no repo evidence
- a copy of a UI token or a one-off implementation detail

## Style

Use short declarative sentences. Name concrete files and measured numbers. Label every claim as measured, inferred, or unknown.
