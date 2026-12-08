# -*- coding: utf-8 -*-
"""Deterministic validator for five-whys reports, in English and in Spanish.

Usage: python -I validate_report.py <report.md> [--lang en|es]

Output: one line per finding, `ERROR  L<n>  R<x>  <message>` or
`WARNING  L<n>  R<x>  <message>` (two spaces between fields). The summary goes
to stderr only. Exit codes: 0 = no ERROR, 1 = some ERROR, 2 = usage error
(no argument, unreadable file, not UTF-8, or an unsupported --lang).

The report language is detected from the first line (`# Five whys:` is English,
`# Porqués:` is Spanish) and can be forced with `--lang`. Rules R1-R15 are the
same for both languages; only the vocabulary and the language of the findings
change. A report that mixes vocabularies (for example `[DEMOSTRADO]` inside an
English report) is an R1 ERROR.

Checks (R<x> = normative rule of the contract of the detected language):

- unreplaced template markers `<...>`, except the anchors `<a id="eN">` and
  the closings `</a>` (applied under R1: non-concrete statement);
- certainty labels (R1): only the three of the active language, with their
  exact spelling; every fact row and every branch level carries exactly one;
- derivation and anchors (R2): `[E#](#e#)` on the same line as a proven
  statement, resolvable anchors, a cited F#/E# for an inference, and no
  actionable root on a branch that ends in a hypothesis;
- countermeasures (R3): depth and feasibility vocabulary;
- branches (R4): every leaf sub-branch declares its stop reason and its root;
  declared stop reasons must use the active language's supported values;
- tree (R6): a mermaid block, and no ASCII tree unless a fallback is declared;
- header (R7): title and metadata fields;
- section order (R10);
- countermeasures and nodes (R11);
- evidence and secrets (R12).

Known limits: it validates the SHAPE of the report, not its truth. The
heuristics are lexical; the secret patterns are surface detection; the section
order only covers the mandatory sections, and the optional rules are not
required.
"""

import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Vocabularies
# ---------------------------------------------------------------------------

# Every spelling that ever counted as a certainty label, in either language.
# Each vocabulary forbids all of them except its own three (S8).
KNOWN_LABELS = (
    "PROVEN",
    "INFERRED/DEDUCED",
    "HYPOTHESIS",
    "DEMOSTRADO",
    "INFERIDO/DEDUCIDO",
    "HIPÓTESIS",
    "Probado",
    "Demostrado",
    "Deducido",
    "Proved",
    "Demonstrated",
    "Deduced",
    "CÓDIGO",
    "CODE",
    "GIT",
    "PRUEBA",
    "TEST",
    "USUARIO",
    "USER",
    "ABIERTA",
    "OPEN",
    "Pendiente",
    "Pending",
)

SHARED_ANCHORS = {
    "Facts": re.compile(r"^\|\s*F\d"),
    "Tree": re.compile(r"^```mermaid"),
    "Countermeasures": re.compile(r"^\|\s*C\d"),
    "Evidence": re.compile(r'^<a id="e'),
}

EN = {
    "code": "en",
    "title": "# Five whys:",
    "labels": ("PROVEN", "INFERRED/DEDUCED", "HYPOTHESIS"),
    "fact_tokens": re.compile(r"\b(?:Fact|Inference|Hecho|Inferencia):"),
    "sections": (
        "Short answer",
        "How to read this report",
        "Problem",
        "Facts",
        "Tree",
        "Branches",
        "Countermeasures",
        "Evidence",
    ),
    "reading_section": "How to read this report",
    "anchors": {
        "Problem": re.compile(r"^\*\*Observable symptom"),
        "Branches": re.compile(r"^### Branch"),
        **SHARED_ANCHORS,
    },
    "branch_heading": re.compile(r"^###\s+Branch\s+([A-Z])\b"),
    "branch_key": "Branches",
    "stop": re.compile(r"\*\*Stop\s+([A-Z]\d*(?:\.\d+)*):"),
    "stop_values": ("actionable", "no evidence", "outside our control", "out of scope"),
    "root": re.compile(r"\*\*ROOT\s+([A-Z]\d*(?:\.\d+)*)\s+\(([^)]*)\)"),
    "actionable": "actionable",
    "no_action": re.compile(r"no\s+action\s+because", re.I),
    "depth": ("Symptom", "Mechanism", "System"),
    "feasibility_ok": "possible",
    "feasibility_prefixes": ("blocked", "not viable"),
    "header": {
        "origin": "Origin",
        "date": "Date:",
        "zone": "Time zone",
        "cycle": "Cycle:",
    },
    "cycles": ("draft", "reviewed", "closed"),
    "captured": "captured:",
    "captured_field": "captured",
    "private_segment": "private",
    "fallback": "fallback",
    "columns": {"node": "Node", "depth": "Depth", "feasibility": "Feasibility"},
    "secret_kinds": {"credential": "credential", "ip": "IP address", "email": "email"},
    "private_path": "reports/private/",
    "private_path_note": "reports/private/ (already under a private path)",
    "messages": {
        "marker": "unreplaced template marker: {marker}",
        "forbidden": "label not allowed: [{label}]; only {allowed}",
        "emoji": "label with an emoji not allowed: {marker}",
        "fact_token": 'token not allowed as a label: "{token}"; use the three certainty labels',
        "fact_labels": "the fact carries {count} certainty labels; it must carry exactly one",
        "branch_label": "branch level {node} carries {count} certainty labels; it must carry exactly one",
        "root_label": "the root statement {node} carries {count} certainty labels; it must carry exactly one",
        "dangling": 'anchor to missing evidence: (#{target}); <a id="{target}"> is missing in Evidence',
        "proven_anchor": "[PROVEN] without an anchor to evidence [E#](#e#) on the same line",
        "evidence_target": "the [PROVEN] citation does not resolve to an entry in the Evidence section",
        "inferred_citation": "[INFERRED/DEDUCED] without a derivation citation: it must name which F# or E# it derives from",
        "uncited": 'evidence <a id="{target}"> is never cited in the body of the report',
        "depth": "invalid Depth: «{value}»; use Symptom, Mechanism or System",
        "feasibility": "invalid Feasibility: «{value}»; use «possible», «blocked — reason» or «not viable — reason»",
        "no_stop": "sub-branch {node} does not declare its Stop (stop reason)",
        "invalid_stop": "sub-branch {node} has an invalid stop reason; use {values}",
        "no_root": "sub-branch {node} ends without a ROOT",
        "hypothesis_root": "a branch that ends in [HYPOTHESIS] cannot have an actionable ROOT: it stays not determined and opens a Q#",
        "root_without_countermeasure": "the actionable ROOT of {node} has no associated countermeasure",
        "unknown_node": "the countermeasure points at Node {node}, which does not exist in Branches",
        "table_column": "the countermeasures table is missing the column «{columns}»",
        "title": "the first line is not the title «# Five whys: <symptom>»",
        "origin": "the header does not declare Origin (project/topic; repo/path; origin of the request)",
        "date": "the header does not declare Date",
        "zone": "the header does not declare Time zone",
        "cycle_missing": "the header does not declare Cycle",
        "cycle_value": "invalid Cycle: {value}; use draft, reviewed or closed",
        "section_order": "section «{name}» is outside the fixed order of the contract",
        "section_missing": "mandatory section «{name}» is missing, or it is outside the contract order",
        "mermaid": "the Tree section does not contain a ```mermaid diagram block",
        "ascii": "ASCII tree (box-drawing characters) not allowed; the tree must be the mermaid diagram or a declared fallback",
        "evidence_date_zone": "evidence without a capture date and time zone",
        "evidence_zone": "evidence without a capture time zone",
        "evidence_capture": "evidence does not declare its capture value (captured: <date> <time zone>)",
        "secret": "possible secret or sensitive data ({kind}); reference it only by location or move it to {path}",
    },
}

ES = {
    "code": "es",
    "title": "# Porqués:",
    "labels": ("DEMOSTRADO", "INFERIDO/DEDUCIDO", "HIPÓTESIS"),
    "fact_tokens": re.compile(r"\b(?:Hecho|Inferencia|Fact|Inference):"),
    "sections": (
        "Respuesta corta",
        "Cómo leer este informe",
        "Problema",
        "Hechos",
        "Árbol",
        "Ramas",
        "Contramedidas",
        "Evidencias",
    ),
    "reading_section": "Cómo leer este informe",
    "anchors": {
        "Problema": re.compile(r"^\*\*Síntoma observable"),
        "Ramas": re.compile(r"^### Rama"),
        "Hechos": SHARED_ANCHORS["Facts"],
        "Árbol": SHARED_ANCHORS["Tree"],
        "Contramedidas": SHARED_ANCHORS["Countermeasures"],
        "Evidencias": SHARED_ANCHORS["Evidence"],
    },
    "branch_heading": re.compile(r"^###\s+Rama\s+([A-Z])\b"),
    "branch_key": "Ramas",
    "stop": re.compile(r"\*\*Parada\s+([A-Z]\d*(?:\.\d+)*):"),
    "stop_values": ("accionable", "sin evidencia", "fuera de nuestro control", "fuera de alcance"),
    "root": re.compile(r"\*\*RAÍZ\s+([A-Z]\d*(?:\.\d+)*)\s+\(([^)]*)\)"),
    "actionable": "accionable",
    "no_action": re.compile(r"sin\s+acci[oó]n\s+porque", re.I),
    "depth": ("Síntoma", "Mecanismo", "Sistema"),
    "feasibility_ok": "posible",
    "feasibility_prefixes": ("bloqueada", "no viable"),
    "header": {
        "origin": "Origen",
        "date": "Fecha:",
        "zone": "Zona horaria",
        "cycle": "Ciclo:",
    },
    "cycles": ("borrador", "revisado", "cerrado"),
    "captured": "capturada:",
    "captured_field": "capturada",
    "private_segment": "private",
    "fallback": "respaldo",
    "columns": {"node": "Nodo", "depth": "Profundidad", "feasibility": "Viabilidad"},
    "secret_kinds": {"credential": "credencial", "ip": "dirección IP", "email": "correo"},
    "private_path": "reports/private/",
    "private_path_note": "reports/private/ (ya en ruta privada)",
    "messages": {
        "marker": "marcador de plantilla sin sustituir: {marker}",
        "forbidden": "etiqueta no permitida: [{label}]; solo {allowed}",
        "emoji": "etiqueta con emoji no permitida: {marker}",
        "fact_token": 'token prohibido como etiqueta: «{token}»; usar las tres etiquetas de certeza',
        "fact_labels": "el hecho lleva {count} etiquetas de certeza; debe llevar exactamente una",
        "branch_label": "el nivel de rama {node} lleva {count} etiquetas de certeza; debe llevar exactamente una",
        "root_label": "el enunciado de raíz {node} lleva {count} etiquetas de certeza; debe llevar exactamente una",
        "dangling": 'ancla a evidencia inexistente: (#{target}); falta <a id="{target}"> en Evidencias',
        "proven_anchor": "[DEMOSTRADO] sin ancla a evidencia [E#](#e#) en la misma línea",
        "evidence_target": "la cita de [DEMOSTRADO] no resuelve a una entrada de la sección Evidencias",
        "inferred_citation": "[INFERIDO/DEDUCIDO] sin cita de derivación: debe nombrar de qué F# o E# deriva",
        "uncited": 'evidencia <a id="{target}"> sin citar en el cuerpo del informe',
        "depth": "Profundidad inválida: «{value}»; usar Síntoma, Mecanismo o Sistema",
        "feasibility": "Viabilidad inválida: «{value}»; usar «posible», «bloqueada — motivo» o «no viable — motivo»",
        "no_stop": "la sub-rama {node} no declara su Parada (razón de parada)",
        "invalid_stop": "la sub-rama {node} tiene una razón de parada inválida; usa {values}",
        "no_root": "la sub-rama {node} termina sin RAÍZ",
        "hypothesis_root": "una rama que termina en [HIPÓTESIS] no puede tener RAÍZ accionable: queda no determinada y abre una Q#",
        "root_without_countermeasure": "la RAÍZ accionable de {node} no tiene contramedida asociada",
        "unknown_node": "la contramedida apunta al Nodo {node}, que no existe en Ramas",
        "table_column": "a la tabla de contramedidas le falta la columna «{columns}»",
        "title": "la primera línea no es el título «# Porqués: <síntoma>»",
        "origin": "la cabecera no declara Origen (proyecto/tema; repo/ruta; origen de la petición)",
        "date": "la cabecera no declara Fecha",
        "zone": "la cabecera no declara Zona horaria",
        "cycle_missing": "la cabecera no declara Ciclo",
        "cycle_value": "Ciclo inválido: {value}; usar borrador, revisado o cerrado",
        "section_order": "la sección «{name}» está fuera del orden fijo del contrato",
        "section_missing": "falta la sección obligatoria «{name}», o está fuera del orden del contrato",
        "mermaid": "la sección Árbol no contiene un bloque de diagrama ```mermaid",
        "ascii": "árbol ASCII (caracteres de caja) no permitido; el árbol debe ser el diagrama mermaid o un respaldo declarado",
        "evidence_date_zone": "evidencia sin fecha y zona horaria de captura",
        "evidence_zone": "evidencia sin zona horaria de captura",
        "evidence_capture": "la evidencia no declara su valor de captura (capturada: <fecha> <zona>)",
        "secret": "posible secreto o dato sensible ({kind}); refiéralo solo por ubicación o muévalo a {path}",
    },
}

VOCABULARIES = {"en": EN, "es": ES}
DEFAULT_LANGUAGE = "en"

LABEL_RE = re.compile(r"\[([^\[\]]+)\]")
EMOJI_RE = re.compile(
    r"\[[^\[\]]*[\u2190-\u2BFF\u2600-\u27BF\U0001F000-\U0001FAFF][^\]\[]*\]"
)

# Free node depth (R4): A1, A1.1, A1.1.1, …
NODE_RE = re.compile(r"^\s*-\s*\*\*([A-Z]\d+(?:\.\d+)*)\*\*")

MARKER_RE = re.compile(r"<([^<>]{1,80})>")
ANCHOR_REF_RE = re.compile(r"\(#([A-Za-z0-9_\-]+)\)")
ANCHOR_DEF_RE = re.compile(r'<a id="([^"]+)"')

SECRET_PATTERNS = (
    (re.compile(
        r"\b(?:password|passwd|api[_-]?key|token|secret|bearer|contrase\u00f1a)\b"
        r"\s*[=:]\s*\S+", re.I), "credential"),
    (re.compile(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b"), "ip"),
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "email"),
)


def detect_language(lines, forced=None):
    """Return the report language code for these lines."""
    if forced in VOCABULARIES:
        return forced
    if lines:
        first = lines[0]
        for code, vocabulary in VOCABULARIES.items():
            if first.startswith(vocabulary["title"]):
                return code
    return DEFAULT_LANGUAGE


def main():
    # Output is always UTF-8, whatever the console or the pipe is
    # (on Windows a pipe would otherwise use cp1252). Whoever reads the output
    # must decode it as UTF-8.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    arguments = sys.argv[1:]
    forced = None
    if "--lang" in arguments:
        position = arguments.index("--lang")
        value = arguments[position + 1] if position + 1 < len(arguments) else ""
        if value not in VOCABULARIES:
            print("Usage: python -I validate_report.py <report.md> [--lang en|es]", file=sys.stderr)
            return 2
        forced = value
        arguments = arguments[:position] + arguments[position + 2:]
    if len(arguments) != 1:
        print("Usage: python -I validate_report.py <report.md> [--lang en|es]", file=sys.stderr)
        return 2

    path = Path(arguments[0])
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"Usage error: cannot read {path} as UTF-8: {exc}", file=sys.stderr)
        return 2

    findings = validate(text, str(path), forced)
    for severity, line, rule, message in findings:
        print(f"{severity}  L{line}  {rule}  {message}")
    errors = sum(1 for f in findings if f[0] == "ERROR")
    warnings = sum(1 for f in findings if f[0] == "WARNING")
    if errors:
        print(f"Result: {errors} ERROR, {warnings} WARNING", file=sys.stderr)
        return 1
    print(f"Result: no ERROR; {warnings} WARNING", file=sys.stderr)
    return 0


def validate(text, path, forced_language=None):
    lines = text.splitlines()
    lang = detect_language(lines, forced_language)
    v = VOCABULARIES[lang]
    findings = []

    def emit(severity, line, rule, message):
        findings.append((severity, line, rule, message))

    def say(key, **values):
        return v["messages"][key].format(**values)

    active = v["labels"]
    forbidden = [label for label in KNOWN_LABELS if label not in active]
    forbidden_re = re.compile(r"\[(" + "|".join(re.escape(l) for l in forbidden) + r")\]")
    label_re = re.compile(r"\[(?:" + "|".join(re.escape(l) for l in active) + r")\]")
    allowed_text = ", ".join(f"[{l}]" for l in active)

    section_index = _sections(lines)
    reading_range = _section_range(section_index, v["reading_section"])

    def inside_reading(i):
        return reading_range[0] <= i <= reading_range[1]

    # --- Header (R7) --------------------------------------------------------
    header_end = section_index.get(v["sections"][0], (len(lines), len(lines)))[0]
    _check_header(lines, header_end, v, emit, say)

    # --- Section order (R10) ------------------------------------------------
    _check_sections(lines, section_index, v, emit, say)

    # --- Template markers (applied under R1) ---------------------------------
    for i, line in enumerate(lines, 1):
        if inside_reading(i):
            continue
        for m in MARKER_RE.finditer(line):
            if m.group(0).startswith("<a id=") or m.group(0) == "</a>":
                continue
            emit("ERROR", i, "R1", say("marker", marker=m.group(0)))

    # --- Forbidden labels (R1) -----------------------------------------------
    for i, line in enumerate(lines, 1):
        if inside_reading(i):
            continue
        for m in forbidden_re.finditer(line):
            emit("ERROR", i, "R1", say("forbidden", label=m.group(1), allowed=allowed_text))
        for m in EMOJI_RE.finditer(line):
            emit("ERROR", i, "R1", say("emoji", marker=m.group(0)))
        for m in v["fact_tokens"].finditer(line):
            emit("ERROR", i, "R1", say("fact_token", token=m.group(0)))

    # --- Labels on facts and on branch levels (R1) ----------------------------
    branches = _branches(lines, v)
    for i, line in enumerate(lines, 1):
        if inside_reading(i):
            continue
        if re.match(r"^\|\s*F\d+\s*\|", line):
            count = len(label_re.findall(line))
            if count != 1:
                emit("ERROR", i, "R1", say("fact_labels", count=count))
        m = NODE_RE.match(line)
        if m:
            count = len(label_re.findall(line))
            if count != 1:
                emit("ERROR", i, "R1", say("branch_label", node=m.group(1), count=count))
        m_root = v["root"].search(line)
        if m_root:
            count = len(label_re.findall(line))
            if count != 1:
                emit("ERROR", i, "R1", say("root_label", node=m_root.group(1), count=count))

    # --- Anchors, derivation, hypotheses (R2) ----------------------------------
    defined = set()
    referenced = []
    evidence_span = _section_range(section_index, v["sections"][7])
    evidence_defined = set()
    for i, line in enumerate(lines, 1):
        for m in ANCHOR_DEF_RE.finditer(line):
            defined.add(m.group(1))
            if evidence_span[0] <= i <= evidence_span[1]:
                evidence_defined.add(m.group(1))
    proven_label = f"[{active[0]}]"
    inferred_label = f"[{active[1]}]"
    hypothesis_label = f"[{active[2]}]"
    for i, line in enumerate(lines, 1):
        if inside_reading(i):
            continue
        for m in ANCHOR_REF_RE.finditer(line):
            referenced.append((i, m.group(1)))
            target = m.group(1)
            if target not in defined:
                emit("ERROR", i, "R2", say("dangling", target=target))
        if proven_label in line and not re.search(r"\[E\d+\]\(#e[0-9_\-]+\)", line):
            emit("ERROR", i, "R2", say("proven_anchor"))
        elif proven_label in line:
            cited = ANCHOR_REF_RE.findall(line)
            if not any(target in evidence_defined for target in cited):
                emit("ERROR", i, "R2", say("evidence_target"))
        if inferred_label in line and not re.search(r"\b[FE]\d", line.split(inferred_label, 1)[1]):
            emit("ERROR", i, "R2", say("inferred_citation"))

    # uncited evidence
    cited = {t for _, t in referenced}
    for i, line in enumerate(lines, 1):
        m = ANCHOR_DEF_RE.search(line)
        if m and m.group(1) not in cited:
            emit("WARNING", i, "R12", say("uncited", target=m.group(1)))

    # --- Branches: stop, root, actionable hypothesis (R4, R2) -------------------
    countermeasures, missing_columns, header_line = _countermeasure_table(lines, v)
    if missing_columns:
        emit("ERROR", header_line, "R11", say("table_column", columns=", ".join(missing_columns)))
        countermeasures = []
    for row in countermeasures:
        depth = row.get(v["columns"]["depth"], "")
        if depth not in v["depth"]:
            emit("ERROR", row["line"], "R3", say("depth", value=depth))
        feasibility = row.get(v["columns"]["feasibility"], "")
        if feasibility != v["feasibility_ok"] and not feasibility.startswith(v["feasibility_prefixes"]):
            emit("ERROR", row["line"], "R3", say("feasibility", value=feasibility))
    _check_branches(branches, countermeasures, v, emit, say, hypothesis_label)

    # --- Tree: mermaid and ASCII (R6) --------------------------------------------
    _check_tree(lines, section_index, v, emit, say)

    # --- Evidence: date and time zone (R12) ---------------------------------------
    _check_evidence(lines, section_index, v, emit, say)

    # --- Secrets (R12) ---------------------------------------------------------------
    in_private = any(p.lower() == v["private_segment"] for p in Path(path).parts)
    for i, line in enumerate(lines, 1):
        for pattern, kind in SECRET_PATTERNS:
            m = pattern.search(line)
            if m:
                severity = "WARNING" if in_private else "ERROR"
                path_text = v["private_path_note"] if in_private else v["private_path"]
                emit(severity, i, "R12", say(
                    "secret",
                    kind=v["secret_kinds"][kind],
                    path=path_text,
                ))

    findings.sort(key=lambda f: (f[1], f[2], f[3]))
    return findings


def _first_section(lines):
    for i, line in enumerate(lines, 1):
        if line.startswith("## "):
            return i
    return len(lines)


def _sections(lines):
    """Index name -> (1-based heading line, inclusive end line)."""
    marks = [(i, line[3:].strip()) for i, line in enumerate(lines, 1) if line.startswith("## ")]
    result = {}
    for pos, (i, name) in enumerate(marks):
        end = marks[pos + 1][0] - 1 if pos + 1 < len(marks) else len(lines)
        result[name] = (i, end)
    return result


def _section_range(section_index, name):
    if name in section_index:
        return section_index[name]
    return (10 ** 9, 10 ** 9)


def _check_header(lines, header_end, v, emit, say):
    if not lines or not lines[0].startswith(v["title"]):
        emit("ERROR", 1, "R7", say("title"))
    header = "\n".join(lines[:header_end])
    meta_line = None
    for i, line in enumerate(lines[:header_end], 1):
        if v["header"]["cycle"] in line or v["header"]["date"] in line:
            meta_line = i
            break
    if v["header"]["origin"] not in header:
        emit("ERROR", meta_line or 1, "R7", say("origin"))
    if v["header"]["date"] not in header:
        emit("ERROR", meta_line or 1, "R7", say("date"))
    if v["header"]["zone"] not in header:
        emit("ERROR", meta_line or 1, "R7", say("zone"))
    m = re.search(re.escape(v["header"]["cycle"]) + r"\s*(\S+)", header)
    if not m:
        emit("ERROR", meta_line or 1, "R7", say("cycle_missing"))
    elif m.group(1) not in v["cycles"]:
        emit("ERROR", meta_line or 1, "R7", say("cycle_value", value=m.group(1)))


def _check_sections(lines, section_index, v, emit, say):
    required = v["sections"]
    present = sorted(
        (section_index[name][0], name) for name in required if name in section_index
    )
    expected_order = {name: pos for pos, name in enumerate(required)}
    positions = [expected_order[name] for _, name in present]
    # out of order: detect the first decreasing pair
    for a in range(len(present) - 1):
        if positions[a] > positions[a + 1]:
            out_of_order_line, name = present[a + 1]
            emit("ERROR", out_of_order_line, "R10", say("section_order", name=name))
            break
    missing = [name for name in required if name not in section_index]
    for name in missing:
        anchor = v["anchors"].get(name)
        target_line = None
        if anchor:
            for i, line in enumerate(lines, 1):
                if anchor.search(line):
                    target_line = i
                    break
        if target_line is None:
            heads = [section_index[name][0] for name in required if name in section_index]
            target_line = min(heads, default=len(lines))
        emit("ERROR", target_line, "R10", say("section_missing", name=name))


def _branches(lines, v):
    """Return [{letter, subs: [{id, start, end, text}]}] from the branches section."""
    result = []
    in_branches = False
    current_branch = None
    current_sub = None
    for i, line in enumerate(lines, 1):
        if line.startswith("## "):
            in_branches = line[3:].strip() == v["branch_key"]
            if in_branches:
                continue
            if current_branch:
                _close_sub(current_branch, current_sub, i - 1)
                current_sub = None
            current_branch = None
        if not in_branches or line.startswith("## "):
            continue
        m_letter = v["branch_heading"].match(line)
        if m_letter:
            if current_branch:
                _close_sub(current_branch, current_sub, i - 1)
            current_branch = {"letter": m_letter.group(1), "subs": []}
            result.append(current_branch)
            current_sub = None
            continue
        m_node = NODE_RE.match(line)
        if m_node and current_branch:
            _close_sub(current_branch, current_sub, i - 1)
            current_sub = {"id": m_node.group(1), "start": i, "end": i, "text": [line]}
            current_branch["subs"].append(current_sub)
            continue
        if current_sub:
            current_sub["end"] = i
            current_sub["text"].append(line)
    if current_branch:
        _close_sub(current_branch, current_sub, len(lines))
    return result


def _close_sub(branch, sub, end):
    if sub:
        sub["end"] = end


def _check_branches(branches, countermeasures, v, emit, say, hypothesis_label):
    known_nodes = set()
    for branch in branches:
        for sub in branch["subs"]:
            known_nodes.add(sub["id"])
    node_column = v["columns"]["node"]
    for branch in branches:
        ids = [s["id"] for s in branch["subs"]]
        for sub in branch["subs"]:
            is_leaf = not any(other.startswith(sub["id"] + ".") for other in ids)
            text = "\n".join(sub["text"])
            stop_hits = list(v["stop"].finditer(text))
            for stop in stop_hits:
                tail = text[stop.end():].split("\n", 1)[0].removeprefix("**").strip()
                reason = re.split(r"\s*(?:—|→)\s*", tail, maxsplit=1)[0].strip()
                if reason not in v["stop_values"]:
                    line = sub["start"] + text[:stop.start()].count("\n")
                    emit("ERROR", line, "R4", say("invalid_stop", node=stop.group(1), values=", ".join(v["stop_values"])))
            roots = list(v["root"].finditer(text))
            if is_leaf and not stop_hits:
                number = sub["start"]
                if roots:
                    number = sub["start"] + text[: roots[0].start()].count("\n")
                emit("ERROR", number, "R4", say("no_stop", node=sub["id"]))
            if is_leaf and not roots:
                number = sub["start"]
                stop_matches = list(v["stop"].finditer(text))
                if stop_matches:
                    number = sub["start"] + text[: stop_matches[0].start()].count("\n")
                emit("ERROR", number, "R4", say("no_root", node=sub["id"]))
            for root in roots:
                root_line = sub["start"] + text[: root.start()].count("\n")
                actionable = v["actionable"] in root.group(2)
                is_hypothesis = hypothesis_label in text
                if actionable and is_hypothesis:
                    emit("ERROR", root_line, "R2", say("hypothesis_root"))
                if actionable and not v["no_action"].search(text) and not any(
                    c[node_column] == sub["id"] or c[node_column] == sub["id"].split(".")[0]
                    for c in countermeasures
                ):
                    emit("ERROR", root_line, "R11", say("root_without_countermeasure", node=sub["id"]))
    for countermeasure in countermeasures:
        node = countermeasure[node_column]
        if node not in known_nodes and not any(n.startswith(node + ".") for n in known_nodes):
            emit("ERROR", countermeasure["line"], "R11", say("unknown_node", node=node))


def _countermeasure_table(lines, v):
    """Return (rows, missing_columns, header_line) for the countermeasures table."""
    key = v["sections"][6]
    needed = (v["columns"]["node"], v["columns"]["depth"], v["columns"]["feasibility"])
    rows = []
    inside = False
    columns = None
    header_cells = None
    header_line = None
    section_line = None
    for i, line in enumerate(lines, 1):
        if line.startswith("## "):
            inside = line[3:].strip() == key
            columns = None
            if inside:
                section_line = i
            continue
        if not inside:
            continue
        if line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if all(set(c) <= {"-", ":", " "} and c for c in cells):
                continue
            if columns is None:
                columns = cells
                header_cells = cells
                header_line = i
                continue
            row = {"line": i}
            for idx, name in enumerate(columns):
                row[name] = cells[idx] if idx < len(cells) else ""
            rows.append(row)
    if header_cells is None:
        # No table at all: every required column is missing.
        if section_line is not None:
            return [], list(needed), section_line
        return [], [], None
    missing = [name for name in needed if name not in header_cells]
    return rows, missing, header_line


def _check_tree(lines, section_index, v, emit, say):
    span = _section_range(section_index, v["sections"][4])
    if span[0] > len(lines):
        return
    body = lines[span[0] - 1: span[1]]
    declared_fallback = re.search(
        r"\b" + re.escape(v["fallback"]) + r"\s*:", "\n".join(body), re.I
    )
    fences = [(span[0] + k, ln) for k, ln in enumerate(body) if ln.strip().startswith("```")]
    if not declared_fallback:
        has_mermaid = any(ln.strip().startswith("```mermaid") for _, ln in fences)
        if not has_mermaid:
            line = fences[0][0] if fences else span[0]
            emit("ERROR", line, "R6", say("mermaid"))
    if declared_fallback:
        # A declared fallback permits the ASCII tree instead of the diagram.
        return
    for i, line in enumerate(lines, 1):
        if re.search(r"[└├┌]──|──[└├┌]", line):
            emit("ERROR", i, "R6", say("ascii"))


def _check_evidence(lines, section_index, v, emit, say):
    token = v["captured"]
    span = _section_range(section_index, v["sections"][7])
    if span[0] > len(lines):
        return
    # An evidence table carries the capture value in a column instead of a field.
    # Each table is read from its own header row, never from a data row and never
    # inherited from a previous table.
    columns = _capture_column_map(lines, span, v["captured_field"])
    for i, line in enumerate(lines, 1):
        # Only entries of the Evidence section are evidence; a navigation anchor
        # elsewhere in the report is not.
        if not span[0] <= i <= span[1] or not ANCHOR_DEF_RE.search(line):
            continue
        if token in line:
            value = line.split(token, 1)[1].split(" · ", 1)[0]
        elif columns.get(i) is not None and line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            index = columns[i]
            if index >= len(cells):
                emit("ERROR", i, "R12", say("evidence_capture"))
                continue
            value = cells[index]
        else:
            emit("ERROR", i, "R12", say("evidence_capture"))
            continue
        date = re.search(r"\d{4}-\d{2}-\d{2}", value)
        zone = re.search(r"[A-Za-zÀ-ÿ]+/[A-Za-z0-9_+\-]+", value) or re.search(r"\bUTC\b", value)
        if not date or not zone:
            emit("ERROR", i, "R12", say("evidence_date_zone" if not date else "evidence_zone"))


def _is_separator(line):
    if not line.strip().startswith("|"):
        return False
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    return bool(cells) and all(set(c) <= {"-", ":", " "} and c for c in cells)


def _normalize_header(cell):
    """Reduce a header cell to its words: drops inline formatting and punctuation."""
    return re.sub(r"[*`_:]", "", cell.strip().lower())


def _capture_column_map(lines, span, field):
    """Map each table row inside the span to its own table's capture column."""
    result = {}
    current = None
    inside_table = False
    for i in range(span[0], span[1] + 1):
        line = lines[i - 1]
        if not line.strip().startswith("|"):
            current = None
            inside_table = False
            continue
        if _is_separator(line):
            continue
        if not inside_table and i < span[1] and _is_separator(lines[i]):
            cells = [_normalize_header(c) for c in line.strip().strip("|").split("|")]
            current = next((idx for idx, cell in enumerate(cells) if field in cell), None)
            inside_table = True
            result[i] = current
            continue
        result[i] = current
    return result


if __name__ == "__main__":
    sys.exit(main())
