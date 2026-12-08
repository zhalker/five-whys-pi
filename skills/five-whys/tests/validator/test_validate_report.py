# -*- coding: utf-8 -*-
"""Tests for validate_report.py, in both report languages.

The suite defines the expected behaviour of
`skills/five-whys/scripts/validate_report.py`. Finding format: one line per
finding, `ERROR|WARNING  L<n>  R<x>  <message>`, where `R<x>` is the rule of
the contract ("Normative rules") that each check applies. Exit codes: 0 without
ERROR, 1 with ERROR, 2 wrong usage.

Each language has its own fixture and its own message fragments: an English
report is validated with the English vocabulary and reports its findings in
English; a Spanish report is validated with the Spanish vocabulary and reports
them in Spanish. A report that mixes the two vocabularies fails R1.
"""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURE_EN = HERE / "fixtures" / "valid-en.md"
FIXTURE_ES = HERE / "fixtures" / "valid-es.md"


def _locate(relative):
    # Resolves assets/scripts both in the repository layout (tests/ sibling of
    # skill/five-whys) and in the flattened installation (with assets/ and
    # scripts/ at the skill root).
    root = HERE.parent.parent
    for candidate in (
        root / "skill" / "five-whys" / relative,
        root / relative,
    ):
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(relative)


TEMPLATE = _locate(Path("assets") / "report-template.md")
SCRIPT = _locate(Path("scripts") / "validate_report.py")

VALID_EN = FIXTURE_EN.read_text(encoding="utf-8")
VALID_ES = FIXTURE_ES.read_text(encoding="utf-8")

# Message catalogue for English reports: key -> (severity, rule, fragment).
CATALOGUE_EN = {
    "template_marker": ("ERROR", "R1", "marker"),
    "forbidden_label": ("ERROR", "R1", "Proved"),
    "missing_label": ("ERROR", "R1", "label"),
    "spanish_label": ("ERROR", "R1", "DEMOSTRADO"),
    "proven_without_anchor": ("ERROR", "R2", "evidence"),
    "dangling_anchor": ("ERROR", "R2", "e9"),
    "inferred_without_citation": ("ERROR", "R2", "citation"),
    "hypothesis_actionable_root": ("ERROR", "R2", "HYPOTHESIS"),
    "invalid_depth": ("ERROR", "R3", "Depth"),
    "invalid_feasibility": ("ERROR", "R3", "Feasibility"),
    "branch_without_stop": ("ERROR", "R4", "Stop"),
    "branch_without_root": ("ERROR", "R4", "ROOT"),
    "missing_mermaid": ("ERROR", "R6", "mermaid"),
    "ascii_tree": ("ERROR", "R6", "ASCII"),
    "header_origin": ("ERROR", "R7", "Origin"),
    "section_order": ("ERROR", "R10", "Problem"),
    "actionable_without_countermeasure": ("ERROR", "R11", "countermeasure"),
    "unknown_node": ("ERROR", "R11", "Node"),
    "evidence_without_zone": ("ERROR", "R12", "time zone"),
    "secret_outside": ("ERROR", "R12", "secret"),
    "secret_in_private": ("WARNING", "R12", "secret"),
    "root_label": ("ERROR", "R1", "root statement"),
    "branch_label_count": ("ERROR", "R1", "exactly one"),
    "section_swapped": ("ERROR", "R10", "outside the fixed order"),
    "table_column": ("ERROR", "R11", "column"),
    "unknown_descendant": ("ERROR", "R11", "A1.9"),
    "evidence_without_date": ("ERROR", "R12", "date and time zone"),
    "evidence_without_capture": ("ERROR", "R12", "capture value"),
    "secret_in_private_es": ("WARNING", "R12", "secreto"),
    "fallback_not_declared": ("ERROR", "R6", "mermaid"),
    "evidence_target": ("ERROR", "R2", "Evidence section"),
}

# Message catalogue for Spanish reports.
CATALOGUE_ES = {
    "template_marker": ("ERROR", "R1", "marcador"),
    "english_label": ("ERROR", "R1", "PROVEN"),
    "invalid_depth": ("ERROR", "R3", "Profundidad"),
    "branch_without_stop": ("ERROR", "R4", "Parada"),
    "secret_in_private_es": ("WARNING", "R12", "secreto"),
}

CATALOGUE = {"en": CATALOGUE_EN, "es": CATALOGUE_ES}

FINDING_PATTERN = re.compile(r"^(ERROR|WARNING)  L(\d+)  (R\d+)  .+$", re.MULTILINE)

_DATE_ZONE = "2026-11-13 11:00 UTC"

_MARKER_VALUES = (
    (re.compile(r"zone|UTC|YYYY-MM-DD HH:MM|capture date", re.I), _DATE_ZONE),
    (re.compile(r"^YYYY-MM-DD$"), "2026-11-13"),
    (re.compile(r"^HH:MM$"), "10:30"),
    (re.compile(r"^E#$|E#"), "E1"),
    (re.compile(r"^(?:n|N)$"), "2"),
)

TEMPLATE_MARKER = re.compile(r"<([^<>]{1,80})>")

def fill_template(text):
    """Replace every `<...>` marker of the template with realistic values."""

    def substitute(marker):
        content = marker.group(1)
        if content.startswith("a id=") or content == "/a":
            return marker.group(0)  # evidence anchors: not template markers
        for pattern, value in _MARKER_VALUES:
            if pattern.search(content):
                return value
        return "sample value"

    filled = text
    for _ in range(2):  # second pass: nested markers already resolved inside
        filled = TEMPLATE_MARKER.sub(substitute, filled)
    return filled


def line_of(text, sub):
    """1-based index of the first line containing `sub`."""
    for n, line in enumerate(text.splitlines(), start=1):
        if sub in line:
            return n
    raise AssertionError(f"Not found in the modified text: {sub!r}")


def run_validator(text, name="report.md", subdir=None, extra_args=None):
    """Write `text` in a temporary directory and run the script with `python -I`."""
    root = Path(tempfile.mkdtemp(prefix="rca-val-red-"))
    target = root / (subdir or "")
    target.mkdir(parents=True, exist_ok=True)
    file_path = target / name
    file_path.write_text(text, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-I", str(SCRIPT), str(file_path), *(extra_args or [])],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.returncode, result.stdout, result.stderr


def findings(stdout):
    """Return the findings as (severity, L, rule, message)."""
    return [
        (m.group(1), int(m.group(2)), m.group(3), m.group(0))
        for m in FINDING_PATTERN.finditer(stdout)
    ]


class ExpectedFinding:
    """Expected finding: severity/rule/fragment from a catalogue and target line."""

    def __init__(self, key, language="en", line=None):
        self.severity, self.rule, self.fragment = CATALOGUE[language][key]
        self.key = key
        self.language = language
        self.line = line


class BaseCases(unittest.TestCase):
    """Cases that need no substitution."""

    def test_english_report_is_valid(self):
        code, out, err = run_validator(VALID_EN, name=FIXTURE_EN.name)
        self.assertEqual(code, 0, f"stderr={err!r}\nstdout={out!r}")
        self.assertFalse(
            [line for line in out.splitlines() if line.startswith("ERROR")],
            f"stderr={err!r} stdout={out!r}",
        )

    def test_spanish_report_is_valid(self):
        code, out, err = run_validator(VALID_ES, name=FIXTURE_ES.name)
        self.assertEqual(code, 0, f"stderr={err!r}\nstdout={out!r}")
        self.assertFalse(
            [line for line in out.splitlines() if line.startswith("ERROR")],
            f"stderr={err!r} stdout={out!r}",
        )

    def test_missing_file_is_usage_error(self):
        with tempfile.TemporaryDirectory(prefix="rca-val-red-") as tmp:
            file_path = Path(tmp) / "missing" / "does-not-exist.md"
            result = subprocess.run(
                [sys.executable, "-I", str(SCRIPT), str(file_path)],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
        self.assertEqual(result.returncode, 2, f"stdout={result.stdout!r} stderr={result.stderr!r}")

    def test_unsupported_language_is_usage_error(self):
        code, out, err = run_validator(VALID_EN, name=FIXTURE_EN.name, extra_args=["--lang", "fr"])
        self.assertEqual(code, 2, f"stdout={out!r} stderr={err!r}")

    def test_raw_english_template_fails(self):
        code, out, err = run_validator(TEMPLATE.read_text(encoding="utf-8"), name=TEMPLATE.name)
        self.assertEqual(code, 1, f"stdout={out!r} stderr={err!r}")
        expected = ExpectedFinding("template_marker", "en")
        self.assertTrue(
            [f for f in findings(out) if f[0] == expected.severity and expected.fragment in f[3]],
            f"missing {expected.key} in:\n{out}",
        )

    def test_forced_language_overrides_detection(self):
        code, out, err = run_validator(VALID_EN, name=FIXTURE_EN.name, extra_args=["--lang", "es"])
        self.assertEqual(code, 1, f"stdout={out!r} stderr={err!r}")
        self.assertIn("la cabecera no declara Origen", out, f"expected Spanish findings:\n{out}")


class EnglishRules(unittest.TestCase):
    """One case per group of rules: a single substitution over the English fixture."""

    def check(self, key, old, new, target=None):
        text = VALID_EN.replace(old, new, 1)
        self.assertNotEqual(text, VALID_EN, "the substitution did not change the text")
        expected = ExpectedFinding(key, "en")
        if target:
            expected.line = line_of(text, target)
        code, out, err = run_validator(text, name=FIXTURE_EN.name)
        self.assertEqual(code, 1, f"stdout={out!r} stderr={err!r}")
        matches = [
            f for f in findings(out)
            if f[0] == expected.severity
            and f[2] == expected.rule
            and expected.fragment in f[3]
        ]
        self.assertTrue(
            matches,
            f"case {key} did not emit {expected.severity} {expected.rule} "
            f"with {expected.fragment!r}:\n{out!r} {err!r}",
        )
        if expected.line is not None:
            for f in matches:
                self.assertEqual(f[1], expected.line, f"{key}: expected line {expected.line}, finding {f[3]!r}")

    def test_header_without_origin(self):
        self.check(
            "header_origin",
            "Origin (other; repo/path: demo/app; internal test example)",
            "Topic: other",
            target="Topic: other",
        )

    def test_section_order_without_problem(self):
        self.check("section_order", "## Problem\n", "", target="**Observable symptom")

    def test_unreplaced_template_marker(self):
        self.check(
            "template_marker",
            "**Observable symptom:** generating the demo report takes several times longer than in the previous iteration.",
            "**Observable symptom:** <what is seen, where and when>",
            target="<what is seen, where and when>",
        )

    def test_forbidden_past_label(self):
        self.check(
            "forbidden_label",
            "the time concentrates in the collection. [PROVEN] [E1](#e1)",
            "the time concentrates in the collection. [Proved] [E1](#e1)",
            target="[Proved]",
        )

    def test_spanish_label_in_english_report(self):
        self.check(
            "spanish_label",
            "| [PROVEN] | [E1](#e1) |",
            "| [DEMOSTRADO] | [E1](#e1) |",
            target="[DEMOSTRADO]",
        )

    def test_branch_level_without_label(self):
        self.check(
            "missing_label",
            "the time concentrates in the collection. [PROVEN] [E1](#e1)",
            "the time concentrates in the collection.",
            target="the time concentrates",
        )

    def test_proven_without_anchor(self):
        self.check("proven_without_anchor", "| [PROVEN] | [E1](#e1) |", "| [PROVEN] | — |", target="| F1 |")

    def test_dangling_anchor(self):
        self.check(
            "dangling_anchor",
            "| F1 | The collection step issues one query per item in the batch | [PROVEN] | [E1](#e1) |",
            "| F1 | The collection step issues one query per item in the batch | [PROVEN] | [E9](#e9) |",
            target="| F1 |",
        )

    def test_inferred_without_citation(self):
        self.check(
            "inferred_without_citation",
            "it reads the data one item at a time. [INFERRED/DEDUCED] (derives from F1/E2)",
            "it reads the data one item at a time. [INFERRED/DEDUCED]",
            target="**A1.1**",
        )

    def test_hypothesis_with_actionable_root(self):
        self.check(
            "hypothesis_actionable_root",
            "> **ROOT B (not determined):** ends in a hypothesis → opens Q1. [HYPOTHESIS]",
            "> **ROOT B (actionable):** ends in a hypothesis. [HYPOTHESIS]",
            target="ROOT B",
        )

    def test_depth_outside_vocabulary(self):
        self.check("invalid_depth", "| Mechanism | possible |", "| Partial | possible |", target="| C1 |")

    def test_feasibility_outside_vocabulary(self):
        self.check("invalid_feasibility", "| possible |", "| maybe |", target="| C1 |")

    def test_not_viable_with_reason_is_valid(self):
        text = VALID_EN.replace("| possible |", "| not viable — the provider does not expose that data |", 1)
        code, out, err = run_validator(text, name=FIXTURE_EN.name)
        self.assertEqual(code, 0, f"stderr={err!r}\nstdout={out!r}")
        self.assertNotIn("Feasibility", out)

    def test_branch_without_stop(self):
        self.check("branch_without_stop", "  - **Stop A1.1:** actionable\n", "", target="**ROOT A")

    def test_branch_without_root(self):
        self.check(
            "branch_without_root",
            "  - > **ROOT A (actionable):** the collection step queries the data one item at a time. [PROVEN] [E1](#e1)\n",
            "",
            target="**Stop A1.1:**",
        )

    def test_tree_without_mermaid(self):
        self.check("missing_mermaid", "```mermaid", "```text", target="```text")

    def test_ascii_tree_without_fallback(self):
        self.check(
            "ascii_tree",
            "Mark as `root` the nodes that conclude as ROOT in Branches.",
            "Mark as `root` the nodes that conclude as ROOT in Branches.\n\nPlain scheme: S └── A1",
            target="└──",
        )

    def test_actionable_root_without_countermeasure(self):
        self.check(
            "actionable_without_countermeasure",
            "| C1 | A1.1 | Group the reads of the collection step into a single query | Mechanism | possible | It does not cover other slow steps | demo team | 2026-11-14 | proposed | Measure the duration with the sample batch: it drops below the threshold |\n",
            "",
            target="**ROOT A",
        )

    def test_unknown_node(self):
        self.check("unknown_node", "| C1 | A1.1 | Group", "| C1 | Z9 | Group", target="| C1 |")

    def test_evidence_without_zone(self):
        self.check(
            "evidence_without_zone",
            "captured: 2026-11-13 11:00 UTC",
            "captured: 2026-11-13 11:00",
            target="**E2**",
        )

    def test_secrets_outside_private(self):
        self.check(
            "secret_outside",
            "**Scope:** the collection step and its access order.",
            "**Scope:** the collection step and its access order. Credential example: password=hunter2."
            " Lab machine: 192.0.2.10. Contact example: ana@example.com.",
            target="password=hunter2",
        )

    def test_secrets_under_private_are_warning(self):
        text = VALID_EN.replace(
            "**Scope:** the collection step and its access order.",
            "**Scope:** the collection step and its access order. Credential example: password=hunter2.",
            1,
        )
        code, out, err = run_validator(text, name=FIXTURE_EN.name, subdir="private")
        expected = ExpectedFinding("secret_in_private", "en")
        matches = [
            f for f in findings(out)
            if f[0] == expected.severity and f[2] == expected.rule and expected.fragment in f[3]
        ]
        self.assertFalse([line for line in out.splitlines() if line.startswith("ERROR")], f"stdout={out!r}")
        self.assertEqual(code, 0, f"stdout={out!r} stderr={err!r}")
        self.assertTrue(matches, f"missing {expected.key}:\n{out!r}")


class SpanishRules(unittest.TestCase):
    """The same engine with the Spanish vocabulary and Spanish findings."""

    def test_english_label_in_spanish_report(self):
        text = VALID_ES.replace("| [DEMOSTRADO] | [E1](#e1) |", "| [PROVEN] | [E1](#e1) |", 1)
        self.assertNotEqual(text, VALID_ES)
        code, out, err = run_validator(text, name=FIXTURE_ES.name)
        self.assertEqual(code, 1, f"stdout={out!r} stderr={err!r}")
        expected = ExpectedFinding("english_label", "es")
        self.assertTrue(
            [f for f in findings(out) if f[0] == "ERROR" and f[2] == "R1" and expected.fragment in f[3]],
            f"missing {expected.key}:\n{out!r}",
        )

    def test_branch_without_stop_in_spanish(self):
        text = VALID_ES.replace("  - **Parada A1.1:** accionable\n", "", 1)
        self.assertNotEqual(text, VALID_ES)
        code, out, err = run_validator(text, name=FIXTURE_ES.name)
        self.assertEqual(code, 1, f"stdout={out!r} stderr={err!r}")
        expected = ExpectedFinding("branch_without_stop", "es")
        self.assertTrue(
            [
                f for f in findings(out)
                if f[0] == "ERROR" and f[2] == "R4" and expected.fragment in f[3]
                and f[1] == line_of(text, "**RAÍZ A")
            ],
            f"missing {expected.key} on the root line:\n{out!r}",
        )

    def test_depth_outside_vocabulary_in_spanish(self):
        text = VALID_ES.replace("| Mecanismo | posible |", "| Parcial | posible |", 1)
        self.assertNotEqual(text, VALID_ES)
        code, out, err = run_validator(text, name=FIXTURE_ES.name)
        self.assertEqual(code, 1, f"stdout={out!r} stderr={err!r}")
        expected = ExpectedFinding("invalid_depth", "es")
        self.assertTrue(
            [f for f in findings(out) if f[0] == "ERROR" and f[2] == "R3" and expected.fragment in f[3]],
            f"missing {expected.key}:\n{out!r}",
        )

    def test_filled_template_passes(self):
        text = fill_template(TEMPLATE.read_text(encoding="utf-8"))
        code, out, err = run_validator(text, name=TEMPLATE.name)
        self.assertEqual(code, 0, f"stderr={err!r}\nstdout={out!r}")


class JudgmentDayFindings(unittest.TestCase):
    """Cases from the judgment round: node depth and the explicit no-action statement."""

    BRANCH_A = (
        "- **A1** Why does it take so long? → the time concentrates in the collection. [PROVEN] [E1](#e1)\n"
        "  - **A1.1** Why is the collection slow? → it reads the data one item at a time. [INFERRED/DEDUCED] (derives from F1/E2)\n"
        "  - **Stop A1.1:** actionable\n"
        "  - > **ROOT A (actionable):** the collection step queries the data one item at a time. [PROVEN] [E1](#e1)\n"
    )

    def test_third_level_without_label_is_error(self):
        text = VALID_EN.replace(
            "  - **Stop A1.1:** actionable\n",
            "    - **A1.1.1** Why does it read one item at a time? → there is no batch path.\n"
            "  - **Stop A1.1:** actionable\n",
            1,
        )
        self.assertNotEqual(text, VALID_EN)
        code, out, err = run_validator(text, name=FIXTURE_EN.name)
        self.assertEqual(code, 1, f"stdout={out!r} stderr={err!r}")
        target = line_of(text, "**A1.1.1**")
        matches = [f for f in findings(out) if f[0] == "ERROR" and f[2] == "R1" and "label" in f[3]]
        self.assertTrue(matches, f"missing ERROR R1 for node A1.1.1:\n{out!r}")
        self.assertIn(target, [f[1] for f in matches], f"finding on another line:\n{out!r}")

    def test_third_level_with_stop_and_root_is_valid(self):
        three_levels = (
            "- **A1** Why does it take so long? → the time concentrates in the collection. [PROVEN] [E1](#e1)\n"
            "  - **A1.1** Why is the collection slow? → it reads the data one item at a time. [INFERRED/DEDUCED] (derives from F1/E2)\n"
            "    - **A1.1.1** Why does it read one item at a time? → the collector has no batch path. [INFERRED/DEDUCED] (derives from F1)\n"
            "    - **Stop A1.1.1:** actionable\n"
            "    - > **ROOT A1.1.1 (actionable):** the collector has no batch path. [INFERRED/DEDUCED] (derives from F1)\n"
        )
        text = VALID_EN.replace(self.BRANCH_A, three_levels, 1)
        self.assertNotEqual(text, VALID_EN)
        text = text.replace("| C1 | A1.1 |", "| C1 | A1.1.1 |", 1)
        code, out, err = run_validator(text, name=FIXTURE_EN.name)
        self.assertEqual(code, 0, f"stderr={err!r}\nstdout={out!r}")

    def test_actionable_root_with_no_action_because_is_valid(self):
        text = VALID_EN.replace(
            "  - > **ROOT A (actionable):** the collection step queries the data one item at a time. [PROVEN] [E1](#e1)",
            "  - > **ROOT A (actionable):** the collection step queries the data one item at a time. [PROVEN] [E1](#e1)"
            " No action because the cost of grouping today exceeds the benefit.",
            1,
        )
        self.assertNotEqual(text, VALID_EN)
        without_c1 = text.replace(
            "| C1 | A1.1 | Group the reads of the collection step into a single query | Mechanism | possible | It does not cover other slow steps | demo team | 2026-11-14 | proposed | Measure the duration with the sample batch: it drops below the threshold |\n",
            "",
            1,
        )
        self.assertNotEqual(without_c1, text, "row C1 was not removed")
        code, out, err = run_validator(without_c1, name=FIXTURE_EN.name)
        self.assertEqual(code, 0, f"stderr={err!r}\nstdout={out!r}")


class CodeRabbitFollowUp(unittest.TestCase):
    """Cases from the CodeRabbit review of the first PR."""

    def check(self, key, old, new, target=None):
        text = VALID_EN.replace(old, new, 1)
        self.assertNotEqual(text, VALID_EN, "the substitution did not change the text")
        expected = ExpectedFinding(key, "en")
        if target:
            expected.line = line_of(text, target)
        code, out, err = run_validator(text, name=FIXTURE_EN.name)
        self.assertEqual(code, 1, f"stdout={out!r} stderr={err!r}")
        matches = [
            f for f in findings(out)
            if f[0] == expected.severity and f[2] == expected.rule and expected.fragment in f[3]
        ]
        self.assertTrue(
            matches,
            f"case {key} did not emit {expected.severity} {expected.rule} "
            f"with {expected.fragment!r}:\n{out!r} {err!r}",
        )
        if expected.line is not None:
            for f in matches:
                self.assertEqual(f[1], expected.line, f"{key}: expected line {expected.line}, finding {f[3]!r}")

    def test_root_statement_without_label(self):
        self.check(
            "root_label",
            "  - > **ROOT A (actionable):** the collection step queries the data one item at a time. [PROVEN] [E1](#e1)",
            "  - > **ROOT A (actionable):** the collection step queries the data one item at a time.",
            target="**ROOT A",
        )

    def test_branch_level_with_two_labels(self):
        self.check(
            "branch_label_count",
            "it reads the data one item at a time. [INFERRED/DEDUCED] (derives from F1/E2)",
            "it reads the data one item at a time. [INFERRED/DEDUCED] [PROVEN] [E1](#e1)",
            target="**A1.1**",
        )

    def test_sections_out_of_document_order(self):
        text = VALID_EN.replace("## Facts\n", "", 1)
        text = text.replace("## Problem\n", "## Facts\n\n## Problem\n", 1)
        self.assertNotEqual(text, VALID_EN)
        code, out, err = run_validator(text, name=FIXTURE_EN.name)
        self.assertEqual(code, 1, f"stdout={out!r} stderr={err!r}")
        expected = ExpectedFinding("section_swapped", "en")
        self.assertTrue(
            [f for f in findings(out) if f[0] == "ERROR" and f[2] == "R10" and expected.fragment in f[3]],
            f"missing out-of-order finding:\n{out!r}",
        )

    def test_countermeasure_header_without_node_column(self):
        self.check(
            "table_column",
            "| # | Node | Action | Depth |",
            "| # | Target | Action | Depth |",
            target="| # | Target |",
        )

    def test_countermeasure_referencing_a_nonexistent_descendant(self):
        self.check(
            "unknown_descendant",
            "| C1 | A1.1 | Group",
            "| C1 | A1.9 | Group",
            target="| C1 |",
        )

    def test_declared_fallback_allows_an_ascii_tree(self):
        text = VALID_EN.replace("```mermaid", "```text", 1)
        text = text.replace(
            "Mark as `root` the nodes that conclude as ROOT in Branches.",
            "Mark as `root` the nodes that conclude as ROOT in Branches."
            " fallback: the target viewer cannot render mermaid.",
            1,
        )
        self.assertNotEqual(text, VALID_EN)
        code, out, err = run_validator(text, name=FIXTURE_EN.name)
        self.assertEqual(code, 0, f"stdout={out!r} stderr={err!r}")
        self.assertNotIn("mermaid", out)

    def test_evidence_capture_value_without_date(self):
        self.check(
            "evidence_without_date",
            "captured: 2026-11-13 11:00 UTC",
            "captured: UTC",
            target="**E2**",
        )

    def test_evidence_without_capture_field(self):
        self.check(
            "evidence_without_capture",
            " · captured: 2026-11-13 11:00 UTC",
            "",
            target="**E2**",
        )

    def test_secret_under_private_path_is_warning_in_spanish(self):
        text = VALID_ES.replace(
            "**Alcance:** el paso de recopilación y su orden de acceso.",
            "**Alcance:** el paso de recopilación y su orden de acceso. Credencial de ejemplo: password=hunter2.",
            1,
        )
        self.assertNotEqual(text, VALID_ES)
        code, out, err = run_validator(text, name=FIXTURE_ES.name, subdir="private")
        expected = ExpectedFinding("secret_in_private_es", "es")
        matches = [
            f for f in findings(out)
            if f[0] == expected.severity and f[2] == expected.rule and expected.fragment in f[3]
        ]
        self.assertFalse([line for line in out.splitlines() if line.startswith("ERROR")], f"stdout={out!r}")
        self.assertEqual(code, 0, f"stdout={out!r} stderr={err!r}")
        self.assertTrue(matches, f"missing {expected.key}:\n{out!r}")


class CodeRabbitSecondRound(unittest.TestCase):
    """Cases from the second CodeRabbit review."""

    def test_a_bare_mention_of_fallback_does_not_declare_one(self):
        text = VALID_EN.replace("```mermaid", "```text", 1)
        text = text.replace(
            "Mark as `root` the nodes that conclude as ROOT in Branches.",
            "Mark as `root` the nodes that conclude as ROOT in Branches."
            " No fallback is needed; the viewer supports Mermaid.",
            1,
        )
        self.assertNotEqual(text, VALID_EN)
        code, out, err = run_validator(text, name=FIXTURE_EN.name)
        self.assertEqual(code, 1, f"stdout={out!r} stderr={err!r}")
        expected = ExpectedFinding("fallback_not_declared", "en")
        self.assertTrue(
            [f for f in findings(out) if f[0] == "ERROR" and f[2] == "R6" and expected.fragment in f[3]],
            f"a plain mention must not exempt the section:\n{out!r}",
        )

    def test_navigation_anchor_outside_evidence_is_ignored(self):
        text = VALID_EN.replace(
            "**Scope:** the collection step and its access order.",
            '<a id="details"></a> **Scope:** the collection step and its access order.',
            1,
        )
        self.assertNotEqual(text, VALID_EN)
        code, out, err = run_validator(text, name=FIXTURE_EN.name)
        self.assertEqual(code, 0, f"stdout={out!r} stderr={err!r}")

    def test_evidence_as_a_table_with_a_capture_column(self):
        table = (
            "| Entry | Type | Captured |\n"
            "|---|---|---|\n"
            '| <a id="e1"></a> **E1** | code | 2026-11-13 10:30 UTC |\n'
            '| <a id="e2"></a> **E2** | measurement | 2026-11-13 11:00 UTC |'
        )
        old_entries = (
            "- <a id=\"e1\"></a> **E1** · type: code · reference: `demo/app/collector.php:42@a1b2c3d` · captured: 2026-11-13 10:30 UTC · persistent: n/a (stable source in the snapshot).\n"
            "- <a id=\"e2\"></a> **E2** · type: measurement · reference: profile output of the sample batch · captured: 2026-11-13 11:00 UTC · persistent: yes.\n"
        )
        text = VALID_EN.replace(old_entries, table, 1)
        self.assertNotEqual(text, VALID_EN, "the evidence section was not replaced")
        code, out, err = run_validator(text, name=FIXTURE_EN.name)
        self.assertEqual(code, 0, f"stdout={out!r} stderr={err!r}")

    def test_evidence_table_row_without_capture_value(self):
        table = (
            "| Entry | Type | Captured |\n"
            "|---|---|---|\n"
            '| <a id="e1"></a> **E1** | code | 2026-11-13 10:30 UTC |\n'
            '| <a id="e2"></a> **E2** | measurement | |'
        )
        old_entries = (
            "- <a id=\"e1\"></a> **E1** · type: code · reference: `demo/app/collector.php:42@a1b2c3d` · captured: 2026-11-13 10:30 UTC · persistent: n/a (stable source in the snapshot).\n"
            "- <a id=\"e2\"></a> **E2** · type: measurement · reference: profile output of the sample batch · captured: 2026-11-13 11:00 UTC · persistent: yes.\n"
        )
        text = VALID_EN.replace(old_entries, table, 1)
        self.assertNotEqual(text, VALID_EN)
        code, out, err = run_validator(text, name=FIXTURE_EN.name)
        self.assertEqual(code, 1, f"stdout={out!r} stderr={err!r}")
        expected = ExpectedFinding("evidence_without_date", "en")
        self.assertTrue(
            [f for f in findings(out) if f[0] == "ERROR" and f[2] == "R12" and expected.fragment in f[3]],
            f"an empty capture cell must fail:\n{out!r}",
        )


class CodeRabbitThirdRound(unittest.TestCase):
    """Cases from the third CodeRabbit review."""

    ENTRIES = (
        "- <a id=\"e1\"></a> **E1** · type: code · reference: `demo/app/collector.php:42@a1b2c3d` · captured: 2026-11-13 10:30 UTC · persistent: n/a (stable source in the snapshot).\n"
        "- <a id=\"e2\"></a> **E2** · type: measurement · reference: profile output of the sample batch · captured: 2026-11-13 11:00 UTC · persistent: yes.\n"
    )

    def test_capture_column_is_not_inferred_from_a_data_row(self):
        table = (
            "| Entry | Type | Reference | Persistent |\n"
            "|---|---|---|---|\n"
            '| <a id="e1"></a> **E1** | code | captured-output-2026-11-13-UTC.txt | n/a |\n'
            '| <a id="e2"></a> **E2** | measurement | profile.txt | yes |'
        )
        text = VALID_EN.replace(self.ENTRIES, table, 1)
        self.assertNotEqual(text, VALID_EN, "the evidence section was not replaced")
        code, out, err = run_validator(text, name=FIXTURE_EN.name)
        self.assertEqual(code, 1, f"a table without a capture column must fail:\n{out!r}")
        expected = ExpectedFinding("evidence_without_capture", "en")
        self.assertTrue(
            [f for f in findings(out) if f[0] == "ERROR" and f[2] == "R12" and expected.fragment in f[3]],
            f"missing capture finding:\n{out!r}",
        )

    def test_each_table_uses_its_own_capture_column(self):
        table = (
            "| Entry | Type | Captured | Reference |\n"
            "|---|---|---|---|\n"
            '| <a id="e1"></a> **E1** | code | 2026-11-13 10:30 UTC | a.txt |\n'
            "\n"
            "| Entry | Type | Reference | Captured |\n"
            "|---|---|---|---|\n"
            '| <a id="e2"></a> **E2** | measurement | snapshot-2026-11-13-UTC.log | |'
        )
        text = VALID_EN.replace(self.ENTRIES, table, 1)
        self.assertNotEqual(text, VALID_EN, "the evidence section was not replaced")
        code, out, err = run_validator(text, name=FIXTURE_EN.name)
        self.assertEqual(code, 1, f"the second table's empty capture must fail:\n{out!r}")
        expected = ExpectedFinding("evidence_without_date", "en")
        self.assertTrue(
            [
                f for f in findings(out)
                if f[0] == "ERROR" and f[2] == "R12" and expected.fragment in f[3]
                and f[1] == line_of(text, "**E2**")
            ],
            f"missing capture finding on the E2 row:\n{out!r}",
        )

    def test_navigation_anchor_cannot_satisfy_an_evidence_citation(self):
        text = VALID_EN.replace(self.ENTRIES.split("\n")[0] + "\n", "", 1)
        text = text.replace(
            "**Scope:** the collection step and its access order.",
            '<a id="e1"></a> **Scope:** the collection step and its access order.',
            1,
        )
        self.assertNotEqual(text, VALID_EN, "the evidence entry was not removed")
        code, out, err = run_validator(text, name=FIXTURE_EN.name)
        self.assertEqual(code, 1, f"an anchor outside Evidence must not satisfy a citation:\n{out!r}")
        expected = ExpectedFinding("evidence_target", "en")
        self.assertTrue(
            [f for f in findings(out) if f[0] == "ERROR" and f[2] == "R2" and expected.fragment in f[3]],
            f"missing evidence-target finding:\n{out!r}",
        )


class CodeRabbitFourthRound(unittest.TestCase):
    """Cases from the fourth CodeRabbit review: capture header forms."""

    ENTRIES = CodeRabbitThirdRound.ENTRIES

    def check_header(self, header):
        table = (
            f"| Entry | Type | {header} |\n"
            "|---|---|---|\n"
            '| <a id="e1"></a> **E1** | code | 2026-11-13 10:30 UTC |\n'
            '| <a id="e2"></a> **E2** | measurement | 2026-11-13 11:00 UTC |'
        )
        text = VALID_EN.replace(self.ENTRIES, table, 1)
        self.assertNotEqual(text, VALID_EN, "the evidence section was not replaced")
        code, out, err = run_validator(text, name=FIXTURE_EN.name)
        self.assertEqual(code, 0, f"header {header!r} must be accepted:\n{out!r} {err!r}")

    def test_formatted_capture_header(self):
        self.check_header("**captured:**")

    def test_descriptive_capture_header_with_zone(self):
        self.check_header("Captured (UTC)")

    def test_descriptive_capture_header_with_at(self):
        self.check_header("Captured at")

    def test_spanish_formatted_capture_header(self):
        table = (
            "| Entrada | Tipo | **capturada:** |\n"
            "|---|---|---|\n"
            '| <a id="e1"></a> **E1** | código | 2026-11-13 10:30 UTC |\n'
            '| <a id="e2"></a> **E2** | medición | 2026-11-13 11:00 UTC |'
        )
        old_entries = (
            "- <a id=\"e1\"></a> **E1** · tipo: código · referencia: `demo/app/recopilador.php:42@a1b2c3d` · capturada: 2026-11-13 10:30 UTC · persistente: no aplica (fuente estable en el snapshot).\n"
            "- <a id=\"e2\"></a> **E2** · tipo: medición · referencia: salida del perfil del lote de ejemplo · capturada: 2026-11-13 11:00 UTC · persistente: sí.\n"
        )
        text = VALID_ES.replace(old_entries, table, 1)
        self.assertNotEqual(text, VALID_ES, "the Spanish evidence section was not replaced")
        code, out, err = run_validator(text, name=FIXTURE_ES.name)
        self.assertEqual(code, 0, f"a formatted Spanish header must be accepted:\n{out!r} {err!r}")


class ScopeStopReasons(unittest.TestCase):
    def test_supported_and_invalid_stop_reasons_in_both_languages(self):
        cases = (
            (VALID_EN, FIXTURE_EN.name, "**Stop A1.1:** actionable", "**Stop A1.1:** ",
             ("actionable", "no evidence", "outside our control — provider policy", "outside our control → provider policy", "out of scope — broker policy excluded by the agreed scope")),
            (VALID_ES, FIXTURE_ES.name, "**Parada A1.1:** accionable", "**Parada A1.1:** ",
             ("accionable", "sin evidencia", "fuera de nuestro control — política del proveedor", "fuera de nuestro control → política del proveedor", "fuera de alcance — política del broker excluida del alcance acordado")),
        )
        for original, name, old, prefix, reasons in cases:
            self.assertIn(old, original)
            for reason in reasons:
                with self.subTest(name=name, reason=reason):
                    code, out, err = run_validator(original.replace(old, prefix + reason, 1), name=name)
                    self.assertEqual((code, out, err), (0, "", "Result: no ERROR; 0 WARNING\n"))
            with self.subTest(name=name, reason="arbitrary"):
                code, out, err = run_validator(original.replace(old, prefix + "unexpected value", 1), name=name)
                self.assertEqual(code, 1)
                line = line_of(original, old)
                message = (
                    "sub-branch A1.1 has an invalid stop reason; use actionable, no evidence, outside our control, out of scope"
                    if name == FIXTURE_EN.name else
                    "la sub-rama A1.1 tiene una razón de parada inválida; usa accionable, sin evidencia, fuera de nuestro control, fuera de alcance"
                )
                self.assertEqual(out, f"ERROR  L{line}  R4  {message}\n")
                self.assertEqual(err, "Result: 1 ERROR, 0 WARNING\n")


if __name__ == "__main__":
    unittest.main()
