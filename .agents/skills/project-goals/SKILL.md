---
name: project-goals
description: Define measurable success criteria with metric, baseline, target, and guardrail for the project and each major subsystem. Use at kickoff, before optimization, when done is ambiguous, when a change needs a success criterion, or when the user asks how we know this worked.
---

# Project goals

Goals decide whether it worked. Principles decide how. Empirical research tests a new ask against both, cheapest falsifying evidence first.

Humans stay in the loop while principles and goals are being built and evaluated. Once those documents are solid and evaluated, agents can make most decisions.

This skill never invents goals that are not present in the project. Surface gaps instead. Do not invent numbers.

Closed loop:

- `.agents/skills/design-principles/SKILL.md` records durable decision rules.
- `.agents/skills/empirical-research/SKILL.md` loads `GOALS.md` as input and judges asks against it.
- Every human override is a candidate for a new or refined goal. After the same override repeats, run this skill again.

## When to use

Load this skill at kickoff, before optimization, when done is ambiguous, when a change needs a success criterion, or when the user asks how we know this worked.

## Locate the canonical file

1. Look for `GOALS.md` at the repo root.
2. If that file is missing, look for `docs/GOALS.md`.
3. If both are missing, say so. Do not write either file yet.

A missing or thin `GOALS.md` is a gap. Empirical research can still gather facts. It cannot produce a full verdict until a human confirms goals.

## Two layers

Keep two layers only:

- 3 to 5 project outcomes
- subsystem metrics for the major parts the project actually has

Start from outcome language, not implementation. A goal names the user-visible or operator-visible result. The metric is how an agent can check that result.

## Every goal has four fields

| Field | Meaning |
| --- | --- |
| metric | What is measured, and how |
| baseline | The current measured value, or `unknown` |
| target | The value that counts as success |
| guardrail | The cliff that must not be crossed while chasing the target |

Metrics must be agent-measurable whenever possible. Prefer commands, tests, timings, counts, and API responses over human-only eyeball checks.

Measure the current baseline before setting targets. If a baseline cannot be measured, mark it `unknown`. Do not invent numbers.

Guardrails prevent optimizing one metric into a cliff. A faster query that drops required samples is not a win if a guardrail forbids that drop.

## Author or update

When `GOALS.md` is missing, thin, or due for revision:

1. Propose goals from measured evidence and from outcomes the project already states.
2. Measure each baseline, or mark it `unknown`.
3. Show the evidence, with file paths, commands, and numbers.
4. Wait for human confirmation before writing `GOALS.md` or `docs/GOALS.md`.

Do not invent goals the project does not have. Do not commit an unconfirmed goals file. A draft may live outside the repo as a proposal labeled not yet confirmed. The canonical file is written only after a human confirms it.

## Judge good enough

When judging whether something is good enough, report before and after numbers against the relevant goals and guardrails. Label each number as measured, inferred, or unknown.

If a confirmed goal was never cited by empirical-research, that is a gap. Name it.

Pass the confirmed file to empirical-research. Do not treat this skill as permission to implement a change.

## Anti-patterns

Reject or rewrite a candidate that has:

- no baseline
- no guardrail
- a human-only eyeball goal
- a target set before the baseline was measured
- an invented number
- a goal that empirical-research never cites

## Style

Use short declarative sentences. Name concrete files and measured numbers. Label every claim as measured, inferred, or unknown.
