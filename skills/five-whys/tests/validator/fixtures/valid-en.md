# Five whys: the demo report takes longer than expected

Origin (other; repo/path: demo/app; internal test example) · Date: 2026-11-13 · Time zone: UTC · Environment and versions: PHP 8, MySQL 8 · Analyzed snapshot: a1b2c3d · Cycle: draft · Version 1 (initial)

## Short answer

The proven root is that the collection step reads the data one item at a time instead of in bulk (A1.1), and the delay follows from it. The main action is a Mechanism countermeasure on that step.

## How to read this report

This report distinguishes three levels of certainty, and only these three:

- **[PROVEN]** — verified with evidence. Everything proven links by anchor to one or more entries in the Evidence section (`[E3](#e3)`); if there is no evidence, it cannot be proven and is downgraded.
- **[INFERRED/DEDUCED]** — a logical consequence of concrete facts or evidence; it always names what it derives from (F#/E#).
- **[HYPOTHESIS]** — a plausible explanation not yet verified. It is never a root: if a branch ends in a hypothesis, its root stays "not determined" and opens an open question (Q#).

In addition, each countermeasure declares its **depth** on an axis independent of certainty: `Symptom` (covers the specific case), `Mechanism` (fixes the failing part) or `System` (closes the class of failure).

Identifiers: `F#` facts · `E#` evidence · `A1, A1.1, …` branch nodes (letter = family) · `Q#` open questions · `C#` countermeasures. The tree (Tree section) shows only IDs and short titles; the detail is in Branches.

## Problem

**Observable symptom:** generating the demo report takes several times longer than in the previous iteration.

**Minimal reproduction:** run the generation with a sample batch and measure the duration.

**Scope:** the collection step and its access order. **Out of scope:** the final rendering and the delivery network.

**Previous findings reconciled:**
| Previous finding (source) | Resolution |
|---|---|
| Note from an earlier conversation: "it looks slow because of the calculations" | Discarded — measured: the time is in data access, not in the calculation (E2) |

## Facts

| # | Fact | Certainty | Evidence |
|---|---|---|---|
| F1 | The collection step issues one query per item in the batch | [PROVEN] | [E1](#e1) |
| F2 | The delay grows linearly with the batch size | [INFERRED/DEDUCED] (derives from F1/E2) | — |

## Tree

```mermaid
flowchart TD
    S["report delay"]
    A1["A1 data access"]
    A1_1["A1.1 query per item"]
    B1["B1 large batch"]

    S --> A1
    A1 --> A1_1
    S --> B1

    classDef proven fill:#e6f4e6,stroke:#060,stroke-width:2px;
    classDef inferred fill:#fdf6e3,stroke:#b58900,stroke-dasharray:4 3;
    classDef hypothesis fill:#f2f2f2,stroke:#999,stroke-dasharray:2 4,color:#666;
    classDef root stroke:#c00,stroke-width:3px;

    class A1 proven;
    class A1_1 root;
    class B1 inferred;
```

> The classes: `proven` (solid, green), `inferred` (dashed, amber), `hypothesis` (dotted, grey), `root` (thick red border). Mark as `root` the nodes that conclude as ROOT in Branches.

## Branches

Families: **occurrence** ("why did it happen?") · **detection** ("why was it not seen?") · **scope** ("why this case / with this impact?"). Add or remove families as the case requires.

### Branch A — occurrence: why does the generation take so long?

- **A1** Why does it take so long? → the time concentrates in the collection. [PROVEN] [E1](#e1)
  - **A1.1** Why is the collection slow? → it reads the data one item at a time. [INFERRED/DEDUCED] (derives from F1/E2)
  - **Stop A1.1:** actionable
  - > **ROOT A (actionable):** the collection step queries the data one item at a time. [PROVEN] [E1](#e1)

### Branch B — detection: why was it not seen before?

- **B1** Why was it not detected? → the batches in the previous tests were small. [HYPOTHESIS]
  - **Stop B1:** out of scope — historical test records are excluded from the agreed scope
  - > **ROOT B (not determined):** ends in a hypothesis → opens Q1. [HYPOTHESIS]

## What is not the cause

| Discarded hypothesis | Evidence that discards it |
|---|---|
| The final calculation causes the delay | [E2](#e2): the profile points at data access, not at the calculation |

## Open questions

| # | Question | How to verify it | Which branch/node it blocks |
|---|---|---|---|
| Q1 | Were the historical batches really small? | Review the records of previous runs | B1 |

## Countermeasures

| # | Node | Action | Depth | Feasibility | If only this is done | Owner | Date | Status | How it is verified |
|---|---|---|---|---|---|---|---|---|---|
| C1 | A1.1 | Group the reads of the collection step into a single query | Mechanism | possible | It does not cover other slow steps | demo team | 2026-11-14 | proposed | Measure the duration with the sample batch: it drops below the threshold |

## Side findings

(optional — delete if it does not apply; it is empty on purpose in this report because it is a minimal example.)

## Independent review

No independent review in this initial version: pending a request when moving to `reviewed`.

## Errata

No errata in version 1.

## Evidence

- <a id="e1"></a> **E1** · type: code · reference: `demo/app/collector.php:42@a1b2c3d` · captured: 2026-11-13 10:30 UTC · persistent: n/a (stable source in the snapshot).
- <a id="e2"></a> **E2** · type: measurement · reference: profile output of the sample batch · captured: 2026-11-13 11:00 UTC · persistent: yes.
