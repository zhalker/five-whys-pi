# Five whys: <symptom in one line>

Origin (<project or topic>; repo/path: <path>; <ticket/customer/session that originated it>) · Date: <YYYY-MM-DD> · Time zone: <IANA zone, e.g. UTC> · Environment and versions: <e.g. language and database versions, branch/build> · Analyzed snapshot: <commit/sha> · Cycle: draft · Version 1 (initial)

## Short answer

<3-5 lines: the roots found and the main action proposed.>

## How to read this report

This report distinguishes three levels of certainty, and only these three:

- **[PROVEN]** — verified with evidence. Everything proven links by anchor to one or more entries in the Evidence section (`[E3](#e3)`); if there is no evidence, it cannot be proven and is downgraded.
- **[INFERRED/DEDUCED]** — a logical consequence of concrete facts or evidence; it always names what it derives from (F#/E#).
- **[HYPOTHESIS]** — a plausible explanation not yet verified. It is never a root: if a branch ends in a hypothesis, its root stays "not determined" and opens an open question (Q#).

In addition, each countermeasure declares its **depth** on an axis independent of certainty: `Symptom` (covers the specific case), `Mechanism` (fixes the failing part) or `System` (closes the class of failure).

Identifiers: `F#` facts · `E#` evidence · `A1, A1.1, …` branch nodes (letter = family) · `Q#` open questions · `C#` countermeasures. The tree (Tree section) shows only IDs and short titles; the detail is in Branches.

## Problem

**Observable symptom:** <what is seen, where and when>.

**Minimal reproduction:** <shortest steps or command that trigger it; if it is not reproducible, say so>.

**Scope:** <what this analysis covers>. **Out of scope:** <what is excluded and why>.

**Previous findings reconciled:**
| Previous finding (source) | Resolution |
|---|---|
| <finding from a previous report/conversation> | Incorporated (F<n>) / Discarded — <reason> |

## Timeline

(optional — delete if it does not apply)

| Time (zone) | Event | Evidence |
|---|---|---|
| <HH:MM> | <event> | <E#> |

## Facts

| # | Fact | Certainty | Evidence |
|---|---|---|---|
| F1 | <observable fact, one statement per row> | [PROVEN] | [E1](#e1) |
| F2 | <deduction from F1> | [INFERRED/DEDUCED] (derives from F1) | — |

## Tree

```mermaid
flowchart TD
    S["symptom"]
    A1["A1 short title"]
    A1_1["A1.1 short title"]
    B1["B1 short title"]

    S --> A1
    A1 --> A1_1
    S --> B1

    classDef proven fill:#e6f4e6,stroke:#060,stroke-width:2px;
    classDef inferred fill:#fdf6e3,stroke:#b58900,stroke-dasharray:4 3;
    classDef hypothesis fill:#f2f2f2,stroke:#999,stroke-dasharray:2 4,color:#666;
    classDef root stroke:#c00,stroke-width:3px;

    class A1 proven;
    class A1_1,B1 inferred;
    class A1_1 root;
```

> The classes: `proven` (solid, green), `inferred` (dashed, amber), `hypothesis` (dotted, grey), `root` (thick red border). Mark as `root` the nodes that conclude as ROOT in Branches.

## Branches

Families: **occurrence** ("why did it happen?") · **detection** ("why was it not seen?") · **scope** ("why this case / with this impact?"). Add or remove families as the case requires.

### Branch A — occurrence: <family question>

- **A1** Why <symptom>? → <short answer>. [PROVEN] [E1](#e1)
  - **A1.1** Why <cause of A1>? → <short answer>. [INFERRED/DEDUCED] (derives from F1/E1)
  - **Stop A1.1:** actionable
  - > **ROOT A (actionable):** <root statement>. [PROVEN] [E1](#e1)
- **A2** Why …? → <answer>. [HYPOTHESIS]
  - **Stop A2:** no evidence
  - > **ROOT A2 (not determined):** ends in hypothesis → opens Q<n>. [HYPOTHESIS]

For an agreed investigation boundary, use `out of scope — <what was excluded and why>` as the stop reason and retain the last supported in-scope finding. This does not imply the excluded cause is outside our control. Ask another why when its answer could change the diagnosis or a countermeasure within scope.

### Branch B — detection: <family question>

(optional — delete if it does not apply)

- **B1** Why <was it not detected>? → <answer>. [PROVEN] [E2](#e2)
  - **Stop B1:** actionable
  - > **ROOT B (actionable):** <statement>. [PROVEN] [E2](#e2)
- **B2** Why …? → <answer>. [INFERRED/DEDUCED] (derives from F2)
  - **Stop B2:** outside our control → why did it affect us so much? <answer>
  - > **ROOT B2 (actionable in impact mitigation):** <statement>. [INFERRED/DEDUCED] (derives from F2)

### Branch C — scope: <family question>

(optional — delete if it does not apply)

- **C1** Why …? → <answer>. [PROVEN] [E3](#e3)
  - **Stop C1:** actionable
  - > **ROOT C (actionable):** <statement>. [PROVEN] [E3](#e3)

## What is not the cause

| Discarded hypothesis | Evidence that discards it |
|---|---|
| <plausible but false explanation> | [E4](#e4): <what proves it is not> |

## Open questions

| # | Question | How to verify it | Which branch/node it blocks |
|---|---|---|---|
| Q1 | <question arising from a branch without evidence> | <command, query or experiment> | A2 |

## Countermeasures

| # | Node | Action | Depth | Feasibility | If only this is done | Owner | Date | Status | How it is verified |
|---|---|---|---|---|---|---|---|---|---|
| C1 | A1.1 | <concrete action> | Mechanism | possible | <residual risk: what it does not cover> | <who> | <YYYY-MM-DD> | proposed | <test or check that validates it> |
| C2 | B1 | <action> | Symptom | blocked — <reason> | <…> | <who> | <…> | discarded | <…> |
| C3 | B2 | <action that mitigates the impact> | System | possible | <residual risk: what it does not cover> | <who> | <YYYY-MM-DD> | proposed | <test or check that validates it> |
| C4 | C1 | <scope action> | Mechanism | possible | <residual risk: what it does not cover> | <who> | <YYYY-MM-DD> | proposed | <test or check that validates it> |

## Side findings

(optional — delete if it does not apply)

- <finding unrelated to the cause but relevant: security, data, repo hygiene…, with certainty and evidence where applicable>.

## Customer response

(optional — delete if it does not apply; customer tickets only. Separated from internal analysis, without jargon or internal data.)

<Plain-language explanation of the problem and its resolution, without infrastructure details, table names or internal paths.>

## Independent review

| Field | Value |
|---|---|
| Who reviewed | <reviewer 1> (blind: without seeing this analysis), <reviewer 2> |
| Snapshot reviewed | <commit/sha or report hash> |
| Rounds | <1st round: <date>; re-judgment: <date>> |
| Findings and resolution | <H-1: <finding about a specific ID> → <resolved how / accepted>> |
| Scope of the approval | Approving this snapshot does not certify the whole theory: it covers <what was reviewed>. |

## Errata

| Date | ID | Retracted statement | Correction | Reason |
|---|---|---|---|---|
| <YYYY-MM-DD> | A1 | ~~<previous incorrect statement>~~ | <what is stated now> | <finding H-<n> from the review> |

## Evidence

- <a id="e1"></a> **E1** · type: code · reference: `path/to/file.php:123@<commit>` · captured: <YYYY-MM-DD HH:MM TZ> · persistent: n/a (stable source in the snapshot).
- <a id="e2"></a> **E2** · type: log · reference: `evidence/<slug>/<file>.log` (persistent copy in `reports/evidence/<slug>/`; the original log rotates after N days) · captured: <capture date + time zone> · persistent: yes.
- <a id="e3"></a> **E3** · type: measurement · reference: <command and output, or hash of the copy> · captured: <capture date + time zone> · persistent: <yes/no>.
- <a id="e4"></a> **E4** · type: doc · reference: <path or URL> · captured: <capture date + time zone> · persistent: <…>.

> Never paste secrets or credentials here: reference only their location.
