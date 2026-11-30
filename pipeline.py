"""pipeline.py - lease clause in, cited rule note (or an honest 'no rule note matched') out.

Steps:
  1 retrieve   find the best-matching RULE NOTES
  2 safeguard  cite-or-abstain: if the best match is too weak, do not answer
  3 write      build the answer from the retrieved clause (offline, extractive)
  4 ground     check every number in the answer appears in the sources
"""
import re

from retrieval import Index

THRESHOLD = 4.0   # minimum BM25 score to flag a clause. Chosen BEFORE the first test run.
MIN_TERMS = 2     # version 2: the best clause must match at least this many different words
ABSTAIN_TEXT = ("No rule note matches this clause, so I won't guess. That does NOT mean the clause is fine. "
                "Ask the Landlord and Tenant Board or a community legal clinic.")


def extractive_writer(question, hits):
    """Offline writer: shows the best rule note itself. It cannot invent text."""
    top = hits[0]["passage"]
    return {"text": top["text"], "clause": top["id"]}


VERDICTS = ("conflicts", "follows", "unclear")
NUMBER = re.compile(r"\$?\d+(?:\.\d+)?%?")


def is_grounded(answer_text, hits, extra=""):
    """Every number/amount in the answer must appear in a retrieved rule note (or in the lease clause itself)."""
    sources = " ".join(h["passage"]["text"] for h in hits) + " " + extra
    return all(n in sources for n in NUMBER.findall(answer_text))


def answer_question(question, index, safeguard=True, threshold=THRESHOLD, writer=extractive_writer, min_terms=1):
    hits = index.search(question, k=3)
    top_score = hits[0]["score"] if hits else 0.0
    n_terms = len(hits[0]["matched"]) if hits else 0
    if safeguard and (top_score < threshold or n_terms < min_terms):
        return {"abstained": True, "reason": "low_score" if top_score < threshold else "too_few_terms", "answer": ABSTAIN_TEXT,
                "clause": None, "verdict": None, "score": top_score, "hits": hits, "engine_error": None}
    engine_error = None
    try:
        draft = writer(question, hits)
    except Exception as e:                       # engine down, bad reply, timeout: fall back, never crash
        engine_error = f"{type(e).__name__}: {e}"
        draft = extractive_writer(question, hits)
    def refuse(why):
        return {"abstained": True, "reason": why, "answer": ABSTAIN_TEXT, "clause": None, "verdict": None,
                "score": top_score, "hits": hits, "engine_error": engine_error}
    if not draft.get("text"):
        return refuse("writer_declined")          # the writer said the notes don't answer it
    if safeguard:
        if draft["clause"] not in {h["passage"]["id"] for h in hits}:
            return refuse("bad_citation")         # cited a note that was never retrieved
        if not is_grounded(draft["text"], hits, extra=question):
            return refuse("not_grounded")         # a number that is not in the notes or the clause
    verdict = draft.get("verdict")
    return {"abstained": False, "reason": None, "answer": draft["text"], "clause": draft["clause"],
            "verdict": verdict if verdict in VERDICTS else None,
            "score": top_score, "hits": hits, "engine_error": engine_error}
