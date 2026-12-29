---
name: empirical-research
description: Evaluate a new ask against confirmed principles and goals using the cheapest observable evidence that could falsify it, then report a verdict without implementing. Use for a new feature request, should we adopt X, architecture forks, unsubstantiated faster or better claims, or before expensive or irreversible work.
---

# Empirical research

Empirical research tests a new ask against principles and goals, cheapest falsifying evidence first. Principles decide how. Goals decide whether it worked.

Humans stay in the loop while principles and goals are being built and evaluated. Once those documents are solid and evaluated, agents can make most decisions.

This skill never implements code and never changes policy. It only reports evidence and a recommendation.

This skill never invents principles or goals that are not present in the project. Surface gaps instead.

Closed loop:

- `.agents/skills/design-principles/SKILL.md` owns `PRINCIPLES.md`. Load that file here.
- `.agents/skills/project-goals/SKILL.md` owns `GOALS.md`. Load that file here.
- A human override of a verdict is a candidate for a new or refined principle or goal. Send that override back to those two skills.

## When to use

Load this skill for a new feature request, should we adopt X, architecture forks, unsubstantiated faster or better claims, or before expensive or irreversible work.

## Procedure

### 1. Load the inputs

Load `PRINCIPLES.md` from the repo root, else `docs/PRINCIPLES.md`. Load `GOALS.md` from the repo root, else `docs/GOALS.md`.

If either file is missing or thin, say so. Research can still gather facts. It cannot produce a full verdict.

Do not invent replacement principles or goals for the missing file. Point the human at design-principles or project-goals and wait for confirmation.

### 2. Restate the ask as a falsifiable claim

Write one sentence of this form:

Doing X will improve a named metric or goal by an observable amount without violating named principles, and we will know by named evidence.

If the ask cannot be made falsifiable, that is the first finding. Stop and report it.

### 3. Identify relevant principles and goals

Name the affected subsystem. List the confirmed principles and goals that apply. If none apply, say so.

### 4. Cheapest discriminating check first

Run the cheapest check that could falsify the claim, in this order:

1. Look it up in source, tests, docs, or history.
2. Measure the baseline.
3. Disposable prototype or side-by-side on identical inputs.
4. Fuller experiment only if the call is still open.

Prefer observable, agent-checkable evidence. Do not skip to a large experiment when a lookup or a baseline measurement would settle the claim.

A disposable prototype is evidence only. Do not merge it. Do not change application functionality as part of this skill.

### 5. Score principles and goals

Score each relevant principle and goal as `supports`, `violates`, `untouched`, or `unknown`. Attach evidence and citations. Label every claim as measured, inferred, or unknown.

### 6. Verdict

End with a short structured report and one call: `adopt`, `adapt`, `reject`, or `ask for more data`.

If principles or goals are missing or thin, the call is `ask for more data` unless the gathered facts already falsify the claim on a measured constraint the project already enforces in code or docs. Even then, say that a full verdict waits on confirmed principles and goals.

Do not implement the change. Do not change policy.

### 7. Residual risk

List residual risks and what additional evidence would change the call.

## Report shape

Keep the report short:

- Ask, restated as a falsifiable claim
- Inputs loaded, including missing or thin files
- Checks run, cheapest first, with measured numbers
- Score table for relevant principles and goals
- Verdict
- Residual risks and the evidence that would change the call

## Style

Use short declarative sentences. Name concrete files and measured numbers. Label every claim as measured, inferred, or unknown.
