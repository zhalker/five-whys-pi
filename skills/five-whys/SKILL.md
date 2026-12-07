---
name: five-whys
description: "Trigger: 5 whys, 5 why, Toyoda, and the Spanish aliases \"5 porqués\", \"cinco porqués\", \"porqués ramificados\". Propose, run and save a branched 5-Whys root-cause report in English following the bundled contract, with a deterministic validator."
license: MIT
metadata:
  author: Tony
  version: "2.0"
---

## Activation Contract

Load this skill only when the user explicitly requests it with one of its trigger phrases: "5 whys", "5 why", "Toyoda", or one of the Spanish functional aliases "5 porqués", "cinco porqués", "porqués ramificados". `/skill:five-whys` also works. Never load it for generic "root cause" requests or model-initiated analysis without an explicit request. Broad words like "root cause" alone do not activate it.

## Hard Rules

- Diagnose and propose countermeasures only; never apply or implement them. Implementing a countermeasure is a separate explicit request.
- Reports are written in the language chosen with `/five-whys:lang` (English by default), from `assets/report-template.md`, obeying `assets/report-contract.md` (the single source of truth; its "Report language" section maps the vocabulary of each language).
- Missing data is asked, never invented. Never fabricate evidence, levels, or conclusions.
- Never edit `.gitignore`. Warn and suggest a line; the decision is the user's.
- Never hardcode user-specific paths, hosts, or private data in reports, evidence, or this skill.
- Updating an existing report bumps its version, records errata, and returns Cycle to `draft`.
- `<skill-dir>` is the directory containing this SKILL.md.

## Decision Gates

Before proposing, check applicability and warn honestly when the method does not fit:

- Active incident: mitigation comes first; analyze afterwards. Offer to defer.
- Obvious local deterministic bug (typo, hardcoded value): the 5-Whys is overkill; say so.

The method pays off when the problem is recurrent, was patched more than once, rests on unverified hypotheses, or has high impact. If none applies, say so in the proposal and let the user decide. Work starts only after the user accepts the proposal.

## Execution Steps

1. **Understand the context.** Read the present data and the purpose the user wants the method for. Ask for anything missing; do not guess it.

2. **Propose before working.** Present a question with exactly this content: understood symptom and detected Origin; scope and out-of-scope; initial branches (occurrence, detection, scope); evidence sources and any access outside the repo; destination path and file name; private or publishable (for a private report, run `git check-ignore -v <planned path>` now and include the warning of step 5 if it is not ignored); whether independent review will be offered. Use the host's structured question tool when available with options Accept / Adjust / Cancel; otherwise ask a plain question. Stop and wait for the answer. Work only on Accept (or an equivalent affirmative), adjusting per Adjust.

3. **Gather evidence read-only.** Investigation does not modify anything; it may delegate exploration to subagents. Before labelling a claim `[HYPOTHESIS]`, attempt one bounded verification; if it fails, open a `Q#` instead of asserting.

4. **Write the report.** In the active language (`en` or `es`, see `/five-whys:lang`), from `assets/report-template.md`, obeying `assets/report-contract.md` and the vocabulary table of its "Report language" section. Store it at `<root>/<folder>/<topic>/reports/<YYYY-MM-DD>-<slug>.md`:
   - `<root>` = output of `git rev-parse --show-toplevel`, else the current working directory.
   - `<folder>` precedence: the name given in the invocation; else an existing `projects/` or `rca/` at the root; else `rca`.
   - `<topic>` from the report's Origin, proposed and editable.
   - File name: capture date plus a short slug.
   - Private reports go to `reports/private/` under the same scheme. Copy volatile evidence to `reports/evidence/<slug>/` (`reports/private/evidence/<slug>/` for a private report) and reference the copy.

5. **Privacy check.** For a private report, run `git check-ignore -v <report path>`. If it is not ignored, warn in the proposal and the final report, and suggest the `.gitignore` line; never edit `.gitignore`.

6. **Validate.** Run `python -I <skill-dir>/scripts/validate_report.py <report> --lang <lang>` (exit 0 = no errors, 1 = errors, 2 = usage error). The validator also detects the language from the title, but passing `--lang` makes the intent explicit. Fix findings and rerun at most 2 times. Report any leftover findings; never hide them.

7. **Semantic self-check.** Confirm: every branch level answers a "why"; each `[PROVEN]` (or `[DEMOSTRADO]`) evidence really supports its claim; previous findings are reconciled in Problem; no levels were invented to reach five. The report's independent review (section "Independent review", contract R15) is executed **only** with the Judgment Day skill (`gentle-ai-judgment-day`): launch its two blind judges (`jd-judge-a` and `jd-judge-b`) concurrently against the report, then canonicalize their findings. Do **not** use code-review mechanisms for it — `gentle-ai-verify` requires a declared high-risk code item and `gentle-ai-worker` is a writer; both correctly refuse a documentation target. For high-impact reports offer Judgment Day as an option, but never trigger it without an explicit user request.

8. **Save a memory pointer.** When memory tools exist, save a pointer with topic `rca/<project>/<case>`: report path, roots, open questions.

9. **Report to the user.** State the path of the new `.md`, every additional file created, the validator result, whether the report is private or publishable, and any `.gitignore` warning.

## Output Contract

Return: report path; additional files created (including evidence copies); validator result and exit code; private/publishable status; `.gitignore` warnings; open questions (`Q#`) left unresolved. No countermeasure was applied.

## References

- `assets/report-contract.md` — normative contract for the report format, in English, with the vocabulary of both report languages.
- `assets/report-template.md` — report skeleton to copy, in English.
- `scripts/validate_report.py` — deterministic validator for both languages (usage in Execution Step 6).
