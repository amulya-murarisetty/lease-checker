"""review_log.py - reported answers and the human review log (plain CSV files).

A student can report a wrong answer. A reviewer must type a reason before
deciding, and every decision is saved with a timestamp.
"""
import csv
import os
import time

DISPUTE_FIELDS = ["id", "time", "question", "shown_clause", "student_note"]
LOG_FIELDS = ["time", "dispute_id", "question", "decision", "reason"]
DECISIONS = ("answer_was_wrong", "answer_was_ok")


def _dir():
    d = os.environ.get("LEASE_DATA_DIR", "data")
    os.makedirs(d, exist_ok=True)
    return d


def _path(name):
    return os.path.join(_dir(), name)


def _read(name):
    p = _path(name)
    if not os.path.exists(p):
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _append(name, fields, row):
    p = _path(name)
    new = not os.path.exists(p)
    with open(p, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if new:
            w.writeheader()
        w.writerow(row)


def add_dispute(question, shown_clause, student_note=""):
    rows = _read("disputes.csv")
    did = f"d{len(rows) + 1}"
    _append("disputes.csv", DISPUTE_FIELDS,
            {"id": did, "time": time.strftime("%Y-%m-%d %H:%M:%S"), "question": question,
             "shown_clause": shown_clause or "(abstained)", "student_note": student_note})
    return did


def pending():
    done = {r["dispute_id"] for r in _read("review_log.csv")}
    return [d for d in _read("disputes.csv") if d["id"] not in done]


def decide(dispute_id, question, decision, reason):
    """A written reason is REQUIRED."""
    if decision not in DECISIONS:
        raise ValueError("decision must be one of " + ", ".join(DECISIONS))
    if not reason or not reason.strip():
        raise ValueError("A written reason is required.")
    _append("review_log.csv", LOG_FIELDS,
            {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "dispute_id": dispute_id,
             "question": question, "decision": decision, "reason": reason.strip()})


def log_rows():
    return _read("review_log.csv")
