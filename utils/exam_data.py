#!/usr/bin/env python3
"""Build the unified, merged question set for one language.

Merges localized and supplemental sources into a single schema:
  * the 76 scenario questions extracted from ccaf/guide_<lang>.md (utils/extract_question.py)
  * the 60 domain questions from the reviewed mock_<lang>.json banks
  * collected and original English scenarios in ccaf/data/imported_en.json

Unified question schema:
  {
    "id": "g12" | "m7",        # stable id, independent of display order
    "source": "guide" | "mock",
    "domain": 1..5,             # CCAF exam domain
    "scenario": "..." | None,   # scenario name (guide questions only)
    "situation": "..." | None,  # context paragraph
    "question": "...",          # the prompt
    "options": [{ "letter", "text", "correct", "explanation" }],
    "correct": "C"
  }

Reviewable sidecars (so classification/dedup decisions live in ccaf/data/, not code):
  ccaf/data/objective_map.json { "<id>": "X.Y", ... } — task per hand-authored question
  ccaf/data/duplicates.json  [ "<mock id>", ... ]      — mock ids dropped as dupes of guide qs
  ccaf/data/mock_<lang>.json [ <unified mock question>, ... ] — reviewed mock set (en/es/pt)
"""
from __future__ import annotations
import json, os, subprocess
from validate_bank import validate

UTILS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(UTILS_DIR)
DATA_DIR = os.path.join(ROOT_DIR, "ccaf", "data")

with open(os.path.join(DATA_DIR, "blueprint.json"), encoding="utf-8") as fh:
    BLUEPRINT = json.load(fh)
DOMAINS = {int(d): (v["name"], v["weight"]) for d, v in BLUEPRINT["domains"].items()}

# Localized domain names (weights are language-independent).
DOMAIN_NAMES = {
    "en": {d: name for d, (name, _) in DOMAINS.items()},
    "es": {1: "Arquitectura y Orquestación de Agentes", 2: "Diseño de Herramientas e Integración MCP",
           3: "Configuración y Flujos de Claude Code", 4: "Ingeniería de Prompts y Salida Estructurada",
           5: "Gestión de Contexto y Confiabilidad"},
    "pt": {1: "Arquitetura e Orquestração de Agentes", 2: "Design de Ferramentas e Integração MCP",
           3: "Configuração e Fluxos do Claude Code", 4: "Engenharia de Prompts e Saída Estruturada",
           5: "Gerenciamento de Contexto e Confiabilidade"},
}

def _read_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def _guide_questions(lang):
    out = subprocess.run(
        ["python3", "utils/extract_question.py", lang, "all"],
        capture_output=True, text=True, cwd=ROOT_DIR,
    ).stdout
    raw = json.loads(out)
    questions = []
    for q in raw:
        # Guide format carries one explanation (for the correct answer only).
        opts = [
            {"letter": o["letter"], "text": o["text"], "correct": o["correct"],
             "explanation": q.get("explanation", "") if o["correct"] else ""}
            for o in q["options"]
        ]
        questions.append({
            "id": f"g{q['global_n']}",
            "source": "guide",
            "domain": None,
            "scenario": q.get("scenario") or None,
            "situation": q.get("situation") or None,
            "question": q.get("question") or "",
            "options": opts,
            "correct": q.get("correct", ""),
        })
    return questions


def objective_themes():
    """{theme letter: theme name} from objectives.json."""
    return _read_json(os.path.join(DATA_DIR, "objectives.json"), {}).get("themes", {})


def _imported_questions(lang):
    # The collected corpus is English only; other languages keep the hand-authored bank.
    return _read_json(os.path.join(DATA_DIR, f"imported_{lang}.json"), [])


def load(lang):
    """Return the merged, domain-tagged, deduped question list for `lang`."""
    dupes = set(_read_json(os.path.join(DATA_DIR, "duplicates.json"), []))
    meta = _read_json(os.path.join(DATA_DIR, "objectives.json"), {})
    subdomain_themes = meta.get("subdomain_themes", {})
    statements = {}
    for d, v in BLUEPRINT["domains"].items():
        for i, text in enumerate(v.get("objectives", []), 1):
            statements[f"{d}.{i}"] = text
    objective_map = _read_json(os.path.join(DATA_DIR, "objective_map.json"), {})

    with open(os.path.join(DATA_DIR, f"mock_{lang}.json"), encoding="utf-8") as fh:
        questions = _guide_questions(lang) + json.load(fh)
    if {q["id"] for q in questions} != set(objective_map):
        raise ValueError(f"{lang}: guide and mock IDs do not match the task map")
    for q in _imported_questions(lang):
        tid = q["task_id"]
        if str(q["domain"]) != tid.split(".")[0] or q["objective"] != statements[tid]:
            raise ValueError(f"{lang}: {q['id']} disagrees with task {tid}")
        questions.append(q)
    merged = []
    for q in questions:
        if q["id"] in dupes:
            continue
        tid = objective_map.get(q["id"], q.get("task_id"))
        if tid not in statements:
            raise ValueError(f"{lang}: unknown task {tid} for {q['id']}")
        q["domain"] = int(tid.split(".")[0])
        q["task_id"] = tid
        q["objective"] = statements[tid]
        q["group"] = subdomain_themes[tid]
        merged.append(q)

    # Group by domain (1..5), preserving discovery order within each domain.
    merged.sort(key=lambda q: q["domain"])
    if validate(BLUEPRINT, merged):
        raise SystemExit(f"{lang}: invalid Architect Foundations bank")
    return merged


if __name__ == "__main__":
    import sys
    lang = sys.argv[1] if len(sys.argv) > 1 else "en"
    qs = load(lang)
    from collections import Counter
    c = Counter(q["domain"] for q in qs)
    print(f"[{lang}] total={len(qs)}  by-domain=" +
          ", ".join(f"D{d}:{c[d]}" for d in sorted(DOMAINS)))
