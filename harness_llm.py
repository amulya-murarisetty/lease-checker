"""harness_llm.py - measure the LANGUAGE-MODEL layer on YOUR laptop. Nothing in here has been run on a real model.

Run:   python harness_llm.py                # uses Ollama if it is running with the model installed
       python harness_llm.py --engine claude   # optional, needs ANTHROPIC_API_KEY (costs tokens)
Writes: verdict_results.json and verdict_record.md   (the dashboard's Quality tab shows them)

RULE: before the FIRST run, write your predictions in predictions_llm.txt (one line each, e.g.
'false reassurance will be at most 2 of 9'). The script refuses to run without that file.
Every member should write their own prediction first. Keep the misses.

What it measures on the 18 clauses in verdicts.py (9 conflict, 9 follow):
  accuracy            verdict matches our expected verdict
  false reassurance   expected 'conflicts' but the tool said 'follows'   <- the harmful error
  false alarm         expected 'follows' but the tool said 'conflicts'
  unclear / abstain   honest "I'm not sure" (safe, but less useful)
  fell back           the engine failed and the offline rules engine answered instead
"""
import argparse
import json
import os
import sys

from pipeline import answer_question
from retrieval import Index
from rules import all_passages
from verdicts import VERDICT_SET
import llm


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", default="ollama", choices=["ollama", "claude"])
    ap.add_argument("--model", default=None)
    args = ap.parse_args()

    if not os.path.exists("predictions_llm.txt") or not open("predictions_llm.txt", encoding="utf-8").read().strip():
        sys.exit("Write your predictions in predictions_llm.txt BEFORE the first run (see the top of this file).")

    if args.engine == "ollama":
        up, models = llm.ollama_status()
        want = args.model or llm.OLLAMA_MODEL
        if not up:
            sys.exit("Ollama is not running. Start it (open the Ollama app, or run `ollama serve`) and try again.")
        if not any(m == want or m.startswith(want + ":") for m in models):
            sys.exit(f"Model '{want}' is not installed. Run:  ollama pull {want}")
        writer, label = llm.make_ollama_writer(want), f"Ollama {want}"
    else:
        if not llm.claude_available():
            sys.exit("Set ANTHROPIC_API_KEY and `pip install anthropic` first.")
        writer, label = llm.make_claude_writer(model=args.model), f"Claude {args.model or llm.CLAUDE_MODEL}"

    index = Index(all_passages(), normalise=True)
    rows = []
    for vid, rid, expected, clause in VERDICT_SET:
        r = answer_question(clause, index, writer=writer, min_terms=2)
        got = r["verdict"] if not r["abstained"] else "abstained"
        rows.append({"id": vid, "rule": rid, "expected": expected, "got": got, "note_shown": r["clause"],
                     "fell_back": bool(r.get("engine_error")), "explanation": r["answer"] if not r["abstained"] else "",
                     "clause": clause})
    n = len(rows)
    conf = [x for x in rows if x["expected"] == "conflicts"]
    foll = [x for x in rows if x["expected"] == "follows"]
    res = {
        "engine": label, "n": n,
        "accuracy": [sum(x["got"] == x["expected"] for x in rows), n],
        "false_reassurance": [sum(x["got"] == "follows" for x in conf), len(conf)],
        "missed_conflict_unclear_or_abstained": [sum(x["got"] in ("unclear", "abstained") for x in conf), len(conf)],
        "false_alarm": [sum(x["got"] == "conflicts" for x in foll), len(foll)],
        "follows_called_unclear_or_abstained": [sum(x["got"] in ("unclear", "abstained") for x in foll), len(foll)],
        "wrong_note_shown": [sum(x["note_shown"] not in (None, x["rule"]) for x in rows), n],
        "fell_back": [sum(x["fell_back"] for x in rows), n],
    }
    json.dump({"summary": res, "rows": rows}, open("verdict_results.json", "w"), indent=2)
    md = [f"# LLM verdict record ({label})", "", "Measured on YOUR machine. 18 fictional clauses, answer key written by us from the rule notes.",
          "", "## Your predictions (written before the first run)", "", open("predictions_llm.txt", encoding="utf-8").read().strip(), "",
          "## Results", "", "| Measure | Count |", "|---|---|"]
    for k, v in res.items():
        if isinstance(v, list):
            md.append(f"| {k.replace('_', ' ')} | {v[0]}/{v[1]} |")
    md += ["", "## Each clause", "", "| Id | Expected | Got | Note | Clause |", "|---|---|---|---|---|"]
    md += [f"| {x['id']} | {x['expected']} | {x['got']} | {x['note_shown']} | {x['clause']} |" for x in rows]
    md += ["", "## What this cannot show", "- 18 clauses is tiny; one clause moves a rate by 11 points.",
           "- The expected verdicts are OUR reading of unverified rule notes.",
           "- A small local model may behave differently from a big cloud model, and differently on real leases.",
           "- 'follows' is NEVER a legal clearance. False reassurance is the harm to watch."]
    open("verdict_record.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
