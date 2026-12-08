# Contract: five-whys report (root-cause analysis)

## Purpose

A five-whys report documents the root-cause analysis of a problem in a way that makes every statement verifiable: what is proven links to openable evidence, what is inferred states where it is deduced from, and hypotheses are never presented as roots. The goal is that another person — or you, six months from now — can reconstruct the reasoning, audit it, and trust only what is proven.

## When to use it (and when not to)

| Use when | Do not use when |
|---|---|
| Recurrent problem, or one already patched more than once | There is an active incident: mitigate first, analyze later |
| The fix "smells like a patch" of the symptom | Obvious local deterministic bug (typo, hardcoded value) |
| There are unverified hypotheses about the cause | Only need to record what changed (that goes to the commit/PR) |
| High impact: data, security, customers | |

## Report structure

Fixed order. `O` = mandatory, `O*` = mandatory if applicable (marked "not applicable" only if it is structurally impossible), `X` = optional.

| # | Section | Type | What it contains |
|---|---|---|---|
| 1 | Header `# Five whys: <symptom>` + metadata | O | Origin (project or topic the report comes from; repo/path; ticket/customer/session that originated it) · Date · Time zone · Environment and versions · Analyzed snapshot (commit/sha) · Cycle: `draft \| reviewed \| closed` · Version N (from: <previous version>) |
| 2 | Short answer | O | 3-5 lines: roots and the main action |
| 3 | How to read this report | O | Fixed text copied from the template; it is not rewritten |
| 4 | Problem | O | Observable symptom, minimal reproduction, scope / out of scope, previous findings reconciled |
| 5 | Timeline | X | Only if there are events with a time |
| 6 | Facts | O | Table: F# \| Fact \| Certainty \| Evidence |
| 7 | Tree | O | Mermaid diagram; only IDs and short titles |
| 8 | Branches | O | Families: occurrence, detection, scope. "Why?" levels with certainty and anchors; stop reason; ROOT per branch |
| 9 | What is not the cause | O* | Discarded hypotheses, with the evidence that discards them |
| 10 | Open questions | O* | Table: Q# \| Question \| How to verify it \| Which branch/node it blocks |
| 11 | Countermeasures | O | Table: C# \| Node \| Action \| Depth \| Feasibility \| If only this is done \| Owner \| Date \| Status \| How it is verified |
| 12 | Side findings | X | Security, data, other topics discovered |
| 13 | Customer response | X | Customer tickets only; separated from internal analysis, without jargon or internal data |
| 14 | Independent review | O* | Who reviewed, reviewed snapshot/hash, rounds, findings by ID and resolution, scope of the approval |
| 15 | Errata | O* | Date \| ID \| Retracted statement (struck through) \| Correction \| Reason |
| 16 | Evidence | O | Table/list: `<a id="eN"></a>` E# · type · reference · captured · persistent copy if volatile |

## Normative rules

**R1 — Three certainty labels, closed.** Every statement (fact, branch level, root, countermeasure premise) carries exactly one of these labels, with this exact spelling: `[PROVEN]`, `[INFERRED/DEDUCED]`, `[HYPOTHESIS]`. No other exists. Prohibited past variants: `[Proved]`, `[Demonstrated]`, `[Deduced]`, `[CODE]`, `[GIT]`, `[TEST]`, `[USER]`, `[OPEN]`, `[Pending]`, `Fact:`, `Inference:`, and any label with an emoji. What is "pending verification" goes to Open questions, not as a label. The TYPE of evidence (code, git, log, …) is an attribute of the entry in Evidence, never a certainty label.

**R2 — [PROVEN] requires an anchor to evidence.** Every `[PROVEN]` must link by anchor to one or more Evidence entries (`[E3](#e3)`) and that evidence must be openable or reproducible. Without evidence, nothing can be said to be proven: it is downgraded to `[INFERRED/DEDUCED]` or `[HYPOTHESIS]`. Every `[INFERRED/DEDUCED]` must name the facts/evidence it derives from (F#/E#). A `[HYPOTHESIS]` is never a root: if a branch ends in a hypothesis, its root is "not determined" and opens a Q# in Open questions.

**R3 — Two separate axes.** Certainty (R1) and correction depth are independent axes; they are never mixed. Countermeasure depth: `Symptom` (covers the specific case) · `Mechanism` (fixes the failing part) · `System` (closes the class of failure).

**R4 — No fixed depth.** The "5" of "5 whys" is a name, not a limit. Finding a verifiable cause does not necessarily end a branch: ask another why if the answer could change the diagnosis or a countermeasure within the agreed scope. Each branch declares its stop reason: a verifiable and actionable root (`actionable`), exhausted evidence (`no evidence`), a cause outside our control (`outside our control`; ask why it affected us so much), or an agreed investigation boundary (`out of scope`). For `out of scope`, record what was excluded and why, without implying it cannot be controlled; retain the last supported in-scope finding. Stop reasons may be followed by an explanation separated with `—` or `→`. No levels are invented to reach five; do not stop at a vague or philosophical answer ("because the business is in a hurry"): the previous level is usually the actionable one.

**R5 — Every level is a "why?".** Evaluations ("was it a mistake to choose X?") are not branch levels: they go to Countermeasures or Side findings.

**R6 — Graphics first, Mermaid mandatory.** Diagrams must be Mermaid (```` ```mermaid flowchart ````) rendered with boxes and rounded nodes ("balloons"). ASCII/ANSI is not allowed except as an explicit fallback if the target viewer does not render Mermaid (and then it is indicated). Style the nodes by certainty with `classDef` (e.g. proven solid, inferred dashed, hypothesis dotted/grey) and mark the roots. The reference example is in the Tree section of the template (`flowchart` with boxes, rounded nodes or `[( )]`, and the root highlighted with `stroke:#c00`). Diagrams are small: IDs and short titles, without repeating the branch text.

**R7 — Origin mandatory.** The header always states the project or topic the report comes from, the repo/path, and the ticket, customer or session that originated the report.

**R8 — Cycle does not certify validity.** The `Cycle` field only states the lifecycle state (`draft | reviewed | closed`). It must not assert validity ("Verified…"): validity is demonstrated in the body of the report.

**R9 — Approval by snapshot.** Independent review approves a specific snapshot (hash). A restructured or new version returns to `draft` until a new review. The review section records the snapshot hash, rounds, findings by ID with their resolution, and the scope of the approval: approving does not certify the whole theory. A new version must carry the review record, or declare that it is not reviewed.

**R10 — No appendices after the conclusion.** New information goes into its corresponding section, the version is bumped (header: Version N, from: <previous version>) and the invalidated statements are retracted in Errata (struck through, citing the ID of the finding that invalidated them).

**R11 — Every actionable root has a countermeasure.** Every actionable root has at least one countermeasure, or an explicit statement "no action because…". Each countermeasure points to its Node (branch ID).

**R12 — Evidence survives the analysis.** Every evidence records the date and time zone of capture. Volatile sources (logs that rotate or truncate, live DB state) require a persistent copy (e.g. `evidence/…` next to the report). Never paste secrets or credentials into evidence: reference only their location.

**R13 — Reconciliation of previous findings.** Findings from previous reports or conversations are reconciled explicitly in Problem: each one is incorporated or discarded with a reason. Nothing true is silently lost.

**R14 — Persistent storage; what is private is not published.** Reports live in a persistent location with the path `<root>/<folder>/<topic>/reports/<YYYY-MM-DD>-<slug>.md`, where `<root>` is the repository root (or the current directory if there is no repository), `<folder>` is `rca` by default — or the name the user chooses; if a folder with a previous convention already exists at the root (e.g. `projects/`), that name is respected — and `<topic>` identifies the topic of the analysis. Persistent copies of volatile evidence go in `<topic>/reports/evidence/<slug>/` (in `<topic>/reports/private/evidence/<slug>/` if the report is private). Never in Downloads or in temporary folders. A report with private or sensitive data (customers, people, internal domains or IPs, server paths, credentials or their location) goes in `<topic>/reports/private/<YYYY-MM-DD>-<slug>.md`, which must be git-ignored: it is kept locally and neither versioned nor published. Only a report without private data, or anonymized, is versioned. If the private report is not git-ignored, a warning is issued and the line to add to `.gitignore` is suggested; adding that line is the user's decision (`.gitignore` is never edited automatically).

**R15 — Independent review recommended for high impact.** For high-impact reports, blind independent review by two reviewers is recommended: in 4 previous cases, statements falsely labelled as proven were detected in 3. That blind review is executed **only** with the Judgment Day skill (`gentle-ai-judgment-day`): its two blind judges (`jd-judge-a` and `jd-judge-b`) are launched in parallel against the report, and the controller canonicalizes the findings. Do not use code-review mechanisms for this: `gentle-ai-verify` (requires a declared high-risk code item) or `gentle-ai-worker` (a writer); both correctly refuse a documentation target.

## Pre-publication checklist

- [ ] Every statement carries one of the three exact labels (R1), with no prohibited labels.
- [ ] Every `[PROVEN]` links by anchor to openable or reproducible evidence (`[EN](#en)`) (R2).
- [ ] All anchors in the document resolve: each `(#eN)` has its `<a id="eN">`.
- [ ] Diagrams are Mermaid with `classDef` by certainty, not ASCII (R6).
- [ ] Each branch declares its stop reason and its ROOT (actionable | not determined) (R4).
- [ ] Every actionable root has a countermeasure or "no action because…" (R11).
- [ ] The Origin header is complete and the Cycle does not assert validity (R7, R8).
- [ ] No secrets or credentials in the text or in the evidence; what is volatile has a persistent copy (R12).
- [ ] Previous findings are reconciled in Problem (R13).
- [ ] The report is in a persistent location (`<folder>/<topic>/reports/<YYYY-MM-DD>-<slug>.md`); if it has private data, it is in `reports/private/`, is neither versioned nor published, and if it is not git-ignored the user has been warned without editing `.gitignore` (R14).
- [ ] If it is a new version: Errata updated and review state carried over or declared (R9, R10).

## Report language

The contract above is written in English and is the only normative document. A report is written in the language selected with `/five-whys:lang`; the rules R1–R15 are identical in both languages and only the vocabulary changes.

| Element | English report | Spanish report |
|---|---|---|
| Title | `# Five whys: <symptom>` | `# Porqués: <síntoma>` |
| Certainty labels | `[PROVEN]`, `[INFERRED/DEDUCED]`, `[HYPOTHESIS]` | `[DEMOSTRADO]`, `[INFERIDO/DEDUCIDO]`, `[HIPÓTESIS]` |
| Mandatory sections, in order | Short answer · How to read this report · Problem · Facts · Tree · Branches · Countermeasures · Evidence | Respuesta corta · Cómo leer este informe · Problema · Hechos · Árbol · Ramas · Contramedidas · Evidencias |
| Optional sections | Timeline · Side findings · Customer response | Cronología · Hallazgos colaterales · Respuesta al cliente |
| Mandatory if applicable (`O*`) | What is not the cause · Open questions · Independent review · Errata | Qué no es la causa · Preguntas abiertas · Revisión independiente · Fe de erratas |
| Header fields | `Origin`, `Date:`, `Time zone`, `Environment and versions`, `Analyzed snapshot`, `Cycle`, `Version` | `Origen`, `Fecha:`, `Zona horaria`, `Entorno y versiones`, `Snapshot analizado`, `Ciclo`, `Versión` |
| `Cycle` values | `draft`, `reviewed`, `closed` | `borrador`, `revisado`, `cerrado` |
| Problem anchor | `**Observable symptom:**` | `**Síntoma observable:**` |
| Branch heading | `### Branch A — occurrence: <question>` | `### Rama A — ocurrencia: <pregunta>` |
| Branch families | occurrence · detection · scope | ocurrencia · detección · alcance |
| Facts columns | Fact · Certainty · Evidence | Hecho · Certeza · Evidencias |
| Stop line | `- **Stop A1.1:** actionable` | `- **Parada A1.1:** accionable` |
| Stop values | `actionable` · `no evidence` · `outside our control` · `out of scope` | `accionable` · `sin evidencia` · `fuera de nuestro control` · `fuera de alcance` |
| Root line | `- > **ROOT A (actionable):** …` | `- > **RAÍZ A (accionable):** …` |
| Root values | `actionable` · `not determined` · `actionable in impact mitigation` | `accionable` · `no determinada` · `accionable en la mitigación de impacto` |
| No-action alternative | `no action because …` | `sin acción porque …` |
| Countermeasure columns | Node · Action · Depth · Feasibility · If only this is done · Owner · Date · Status · How it is verified | Nodo · Acción · Profundidad · Viabilidad · Si solo se hace esto · Responsable · Fecha · Estado · Cómo se verifica |
| `Depth` values | `Symptom`, `Mechanism`, `System` | `Síntoma`, `Mecanismo`, `Sistema` |
| `Feasibility` values | `possible`, `blocked — <reason>`, `not viable — <reason>` | `posible`, `bloqueada — <motivo>`, `no viable — <motivo>` |
| Evidence fields | `type:`, `reference:`, `captured:`, `persistent:` | `tipo:`, `referencia:`, `capturada:`, `persistente:` |
| Declared fallback of the tree | `fallback` | `respaldo` |
| Private reports and evidence | `reports/private/` | `reports/private/` (the same path in every language) |

Two conventions are part of the vocabulary:

- A declared tree fallback is written as `fallback: <reason the viewer cannot render Mermaid>` (`respaldo: <motivo>` in Spanish). A bare mention of the word does not declare anything; the label form is what exempts the section from the Mermaid requirement.
- Evidence is written as a list entry (`- <a id="e1"></a> **E1** · type: … · captured: …`) or as a table with the same fields as columns, including a capture column. In both forms every entry carries the capture date and its time zone.

A report uses one vocabulary only. Mixing them (for example `[DEMOSTRADO]` inside an English report) is an R1 error, and the validator applies the same rule in both directions.

The templates are written in English. A report in Spanish keeps every fixed text of the template — title, "How to read this report", the class legend of the tree — translated with the same content and the section names of the table above; nothing is added or dropped.
