#!/usr/bin/env python3
"""Validate and render the four English-only practice tracks."""
import argparse
import json
from pathlib import Path

import build_exam_html as engine
from blueprint import expected_draw
from validate_bank import validate

ROOT = Path(__file__).resolve().parents[1]
# Track directory -> official code, role, level, public page slug.
TRACKS = {
    "ccap": ("CCAR-P", "Architect", "Professional", "professional"),
    "ccdf": ("CCDV-F", "Developer", "Foundations", "developer"),
    "ccdp": ("CCDV-P", "Developer", "Professional", "developer-professional"),
    "ccaof": ("CCAO-F", "Associate", "Foundations", "associate"),
}


def build(track, check_only=False):
    code, role, level, slug = TRACKS[track]
    data = ROOT / track / "data"
    output = ROOT / track / "dist"
    blueprint = json.loads((data / "objectives.json").read_text(encoding="utf-8"))
    questions = json.loads((data / "questions.json").read_text(encoding="utf-8"))
    exam = blueprint["_exam"]
    if exam["code"] != code or exam["items"] != exam["scored_items"] + exam["unscored_items"]:
        raise ValueError(f"{track}: check the exam code and item counts")
    domains = blueprint["domains"]
    draw = expected_draw(domains, exam["scored_items"])
    guidance = json.loads((data / "objective_guidance.json").read_text(encoding="utf-8"))
    tasks = {f"{d}.{i}" for d, v in domains.items() for i in range(1, len(v["objectives"]) + 1)}
    if set(guidance) != tasks or any(not g.get(k, "").strip() for g in guidance.values()
                                     for k in ("explanation", "example", "guidance")):
        raise ValueError(f"{code}: incomplete objective guidance, check {tasks ^ set(guidance)}")
    if validate(blueprint, questions):
        raise SystemExit(1)
    if check_only:
        return

    ui = dict(engine.UI["en"])
    ui["draw_note_full"] = (
        "Each attempt draws {n} of {bank} questions. "
        f"{code} allows {exam['minutes']} minutes. "
        f"{exam['scored_items']} questions count toward your score and "
        f"{exam['unscored_items']} are unscored. Answer them all."
    )
    ui["threshold_note"] = (
        "Practice target: {p}/1000. Scored questions per domain: "
        + "/".join(map(str, draw.values()))
        + ". Multiple-response questions require all correct choices."
    )
    common = dict(
        questions=questions,
        domains_js={d: {"name": v["name"], "weight": v["weight"]} for d, v in domains.items()},
        ui=ui,
        per_domain=draw,
        unscored=exam["unscored_items"],
        exam_minutes=exam["minutes"],
        pass_score=exam["pass_score"],
        pass_pct=round(exam["pass_score"] / exam["scale"][1] * 100),
        store_key=code.lower().replace("-", "") + "-exam-en",
        lang_attr="en",
        exam_code=code,
        report_map={task: task for task in sorted(tasks)},
        legacy_tasks=blueprint.get("_legacy_tasks"),
    )
    engine.render_page(
        title=f"Claude Certified {role} — {level} Practice Exam",
        page_title=f"{role} {level} Practice Exam · Ravn",
        out_path=str(output / "exam_en.html"),
        bank_href=f"bank-{slug}-en.html",
        **common,
    )
    engine.render_page(
        title=ui["browse_title"],
        page_title=f"{role} {level} {ui['browse_title']} · Ravn",
        out_path=str(output / "bank_en.html"),
        view="bank",
        exam_href=f"{slug}-en.html",
        **common,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("track", nargs="?", choices=TRACKS)
    parser.add_argument("--check", action="store_true", help="validate without writing pages")
    args = parser.parse_args()
    for track in [args.track] if args.track else TRACKS:
        build(track, args.check)
