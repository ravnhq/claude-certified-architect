"""Validate practice questions against their current exam objectives and answer keys."""
from __future__ import annotations
import re
from blueprint import expected_draw
from collections import Counter

# Option letters are reassigned when the bank is rebalanced, so an explanation
# that points at "option D" or "C below" silently becomes wrong. The keyword is
# matched in both cases, because "Option D fails because..." at the start of a
# sentence is the usual way to write it; the letter stays uppercase on purpose.
# re.IGNORECASE over the whole pattern would flag the ordinary phrase "see a
# cost spike".
#
# A reference to a letter the item does not have is broken today and fails. One
# that resolves is only a hazard: utils/import_practice_bank.py keeps the practice bank's
# option order, and the exam engine never shuffles options, so the reference is
# still accurate — it warns instead, because a handful of imported explanations
# use it and rewriting third-party rationale to satisfy a style rule would be a
# worse trade than flagging it.
CROSS_REF = re.compile(r'\b(?:[Oo]ptions?|[Ss]ee)\s+([A-H])\b|\b([A-H])\s+(?:below|above)\b')

# The stem of a multiple-response item must state the same count the item is
# keyed to. A stem that says "(Select TWO.)" on an item keyed to three answers
# renders under a "Select 3 responses." badge, and all-or-nothing scoring then
# marks a candidate who obeys the stem wrong.
SELECT_WORD = re.compile(r'\bselect\b', re.IGNORECASE)
NUMBER_RE = re.compile(r'\b(one|two|three|four|five|[1-5])\b', re.IGNORECASE)
NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5}


def stated_select_counts(question: str) -> list[int]:
    """Every count the stem states after the word "select".

    The number is not always the token right after "select" — a stem may write
    "Select the TWO configuration changes" — so read the rest of that sentence
    and take its first number. Prose elsewhere in the stem is ignored.
    """
    counts = []
    for m in SELECT_WORD.finditer(question):
        sentence = re.split(r'[.?!)]', question[m.end():m.end() + 60], maxsplit=1)[0]
        found = NUMBER_RE.search(sentence)
        if found:
            word = found.group(1).lower()
            counts.append(NUMBER_WORDS.get(word) or int(word))
    return counts


LETTERS = "ABCDEFGH"


def validate(blueprint, items):
    exam = blueprint["_exam"]
    print(exam["code"])
    domains = blueprint["domains"]
    draw = expected_draw(domains, exam["scored_items"])
    official = {int(d): v["objectives"] for d, v in domains.items()}
    tasks = {f"{d}.{i}": (d, obj) for d, objs in official.items()
             for i, obj in enumerate(objs, 1)}
    errors, warnings, seen_ids = [], [], set()
    signatures = {}

    def err(item_id, msg):
        errors.append(f"{item_id}: {msg}")

    def warn(msg):
        warnings.append(msg)

    for q in items:
        qid = q.get("id", "<no id>")
        if qid in seen_ids:
            err(qid, "duplicate id")
        seen_ids.add(qid)

        dom = q.get("domain")
        # IDs persist across blueprint revisions. Their original domain can
        # differ from the new one, so check the current task and its title.
        if not re.fullmatch(r"[a-z0-9.-]+", qid):
            err(qid, "invalid question id")
        if tasks.get(q.get("task_id")) != (dom, q.get("objective")):
            err(qid, f"task {q.get('task_id')} does not match domain {dom} and objective")

        # `situation` is optional: an imported item whose stem is a single
        # sentence is all ask and no scenario, and the page omits the block.
        if not (q.get("question") or "").strip():
            err(qid, "empty question")

        opts = q.get("options") or []
        # Catch identical items even when the answer order has changed.
        stem = (q.get("situation") or "") + " " + (q.get("question") or "")
        signature = (" ".join(stem.casefold().split()),
                     tuple(sorted(" ".join(o["text"].casefold().split()) for o in opts)))
        if signature in signatures:
            err(qid, f"duplicate of {signatures[signature]}")
        signatures[signature] = qid
        letters = [o.get("letter") for o in opts]
        if letters != list(LETTERS[:len(opts)]):
            err(qid, f"option letters must be sequential from A, got {letters}")
        for o in opts:
            if not (o.get("text") or "").strip():
                err(qid, f"option {o.get('letter')} has empty text")
            # Guide scenarios carry one rationale for the winning choice.
            if (q.get("source") != "guide" or o.get("correct")) and not (o.get("explanation") or "").strip():
                err(qid, f"option {o.get('letter')} has empty explanation")
            for m in CROSS_REF.finditer(o.get("explanation") or ""):
                ref = m.group(1) or m.group(2)
                if ref not in letters:
                    err(qid, f"option {o.get('letter')} explanation references option {ref}, "
                             f"which this item does not have")
                else:
                    warn(f"{qid}: option {o.get('letter')} explanation refers to option "
                         f"{ref} by letter")

        correct = q.get("correct")
        select = q.get("select", 1 if q.get("source") in ("mock", "guide") else None)
        flagged = sorted(o["letter"] for o in opts if o.get("correct"))
        is_multi = isinstance(correct, list)

        stem = q.get("question") or ""
        stated = stated_select_counts(stem)
        if is_multi:
            # Multiple-response items normally offer five or more, but the
            # corpus holds one four-option "pick two", which is still a real
            # item with two distractors. What is never acceptable is a key that
            # covers every option, leaving nothing to discriminate on.
            if not 4 <= len(opts) <= 8:
                err(qid, f"multiple-response items need 4-8 options, got {len(opts)}")
            if len(correct) >= len(opts):
                err(qid, f"every one of the {len(opts)} options is keyed correct")
            if not 2 <= len(correct) <= 5:
                err(qid, f"multiple-response items select 2-5, got {len(correct)}")
            if not stated:
                err(qid, "multiple-response question does not state how many to select")
            # One stated count must be the keyed one; another may be prose the
            # scan above picked up ("...neither of those two changes..." on an
            # item keyed to three). What must never happen is a stem that states
            # only a count the key contradicts.
            elif len(correct) not in stated:
                err(qid, f"stem asks the candidate to select {sorted(set(stated))}, "
                         f"but the item is keyed to {len(correct)} answer(s)")
        else:
            if not 4 <= len(opts) <= 8:
                err(qid, f"single-response items need 4-8 options, got {len(opts)}")
            if any(n != 1 for n in stated):
                err(qid, f"single-response stem asks the candidate to select {sorted(set(stated))}")

        key = sorted(correct) if is_multi else [correct]
        if key != flagged:
            err(qid, f"answer key {key} disagrees with option correct flags {flagged}")
        if select != len(key):
            err(qid, f"select={select!r} does not match {len(key)} correct answer(s)")
        for L in key:
            if L not in letters:
                err(qid, f"answer key letter {L} is not an option")

    if len(items) < exam["items"]:
        errors.append("not enough distinct questions for a full attempt")
    by_domain = Counter(q.get("domain") for q in items)
    for d, quota in draw.items():
        if by_domain[int(d)] < quota:
            errors.append(f"domain {d}: bank smaller than scored quota {quota}")
    covered = {q.get("task_id") for q in items}
    for task in sorted(tasks.keys() - covered):
        errors.append(f"no question covers {task}")

    multi = sum(1 for q in items if isinstance(q.get("correct"), list))
    print(f"{len(items)} questions, {multi} multi-response, {len(covered)}/{len(tasks)} objectives")
    print(f"Scored draw: {draw}, plus {exam['unscored_items']} unscored")
    if warnings:
        print(f"\n{len(warnings)} warning(s):")
        for w in warnings:
            print(f"  ! {w}")

    if errors:
        print(f"\nFAILED — {len(errors)} problem(s):")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("\nOK — bank matches the official blueprint.")
    return 0
