"""harness.py - the test record for LeaseChecker.

Run:  python harness.py
Writes: results.json and test_record.md

HONESTY RULES
  1. PREDICTIONS are written below BEFORE each test is first run and are never
     edited afterwards. A miss is reported as a miss.
  2. TEST 1 uses the 'dev' questions. After we look at its failures and make a fix,
     TEST 2 re-tests on 'fresh' questions that were never used to build the fix.
  3. Every rate is shown with numerator / denominator. The sets are SMALL.
  4. The policies, questions and ESL-style wording were written by the team
     (and this assistant), so results show how the system behaves on OUR data,
     not on real students.
"""
import json
import os

from metrics import classify, fairness, rate
from pipeline import answer_question
from rules import all_passages
from clauses import GROUPS, build_items
from retrieval import Index, keyword_baseline

PASSAGES = all_passages()
INDEX_V1 = Index(PASSAGES)

# ----------------------------- systems under test ----------------------------
def sys_keyword(q):
    h = keyword_baseline(q, PASSAGES)
    return {"abstained": False, "answer": h["passage"]["text"], "clause": h["passage"]["id"], "score": h["score"]}

def sys_a(q):   # BM25 retrieval, NO safeguard: always answers
    return answer_question(q, INDEX_V1, safeguard=False)

def sys_b(q):   # + cite-or-abstain safeguard (version 1)
    return answer_question(q, INDEX_V1, safeguard=True)

SYSTEMS_T1 = {"keyword baseline (no AI)": sys_keyword, "A: BM25, no safeguard": sys_a, "B: v1 with cite-or-abstain": sys_b}

# ----------------------------- predictions (TEST 1) --------------------------
# Written BEFORE the first run of Test 1 and never edited afterwards.
# Dev set = 16 problem clauses + 8 no-rule clauses (7 plain, 1 compliant), each in 3 wordings.
PRED_T1 = [
    ("A answers (flags) every clause that has no matching rule note", ">= 95% of the 24 no-rule items"),
    ("B: formal-wording group correct rate on problem clauses", "between 50% and 95%"),
    ("B: typo group is at least 10 points below the formal group", "yes"),
    ("B: plain-wording group is below the formal group", "yes"),
    ("B: unsupported flags on no-rule clauses (all groups)", "<= 40%"),
    ("A: at least 1 wrong-rule answer in the formal group", "1 to 5 of 16"),
    ("A is at least as accurate as the keyword baseline on the formal group", "yes"),
    ("B fairness verdict is not OK (impact ratio below 0.80)", "yes"),
    ("B wrongly flags the compliant clause C01 in at least 2 of its 3 wordings (known limit)", "yes"),
]

# ------------------------- version 2 (the revision) --------------------------
INDEX_V2 = Index(PASSAGES, normalise=True)

def sys_c(q):   # + stemming, typo correction, small synonym list, and a 2-matched-words rule
    return answer_question(q, INDEX_V2, safeguard=True, min_terms=2)

SYSTEMS_T2 = {"keyword baseline (no AI)": sys_keyword, "B: v1 with cite-or-abstain": sys_b, "C: v2 after revision": sys_c}

# ----------------------------- predictions (TEST 2) --------------------------
# Written after Test 1 and the revision, BEFORE the first run on the fresh clauses.
# Fresh set = 10 problem clauses + 5 no-rule clauses (4 plain: U08-U11, 1 compliant: C02), each in 3 wordings.
PRED_T2 = [
    ("C typo-group correct rate is higher than B's typo-group rate (fresh)", "yes"),
    ("C total correct (all groups) is at least B's total correct (fresh)", "yes"),
    ("C unsupported flags on no-rule clauses are no more than B's (fresh)", "yes"),
    ("C formal-group correct rate (fresh)", "between 50% and 90%"),
    ("C impact ratio on fresh clauses is at least 0.80 (low confidence: n is tiny)", "no"),
    ("C still has at least 1 wrong-rule answer in the fresh formal group", "yes"),
    ("C total correct is at least the keyword baseline's total correct (fresh)", "yes"),
    ("C wrongly flags the compliant clause C02 in at least 2 of 3 wordings (known limit)", "yes"),
    ("C wrongly flags at least 1 of the 12 no-rule fresh items U08-U11 (e.g. laundry hours vs entry hours)", "yes"),
]

def run(items, system):
    rows = []
    for it in items:
        res = system(it["question"])
        rows.append({"item": it, "result": res, "outcome": classify(it, res)})
    return rows

def summarize(rows):
    out = {"by_group": {}}
    for g in GROUPS:
        gr = [r for r in rows if r["item"]["group"] == g]
        ans = [r for r in gr if r["item"]["gold"] is not None]
        una = [r for r in gr if r["item"]["gold"] is None]
        out["by_group"][g] = {
            "answerable": len(ans),
            "correct": sum(r["outcome"] == "correct" for r in ans),
            "wrong_clause": sum(r["outcome"] == "wrong_clause" for r in ans),
            "missed": sum(r["outcome"] == "missed" for r in ans),
            "unanswerable": len(una),
            "correct_abstain": sum(r["outcome"] == "correct_abstain" for r in una),
            "unsupported_answer": sum(r["outcome"] == "unsupported_answer" for r in una),
        }
    bg = out["by_group"]
    out["fairness"] = fairness({g: bg[g]["correct"] for g in GROUPS}, {g: bg[g]["answerable"] for g in GROUPS})
    out["totals"] = {k: sum(bg[g][k] for g in GROUPS) for k in
                     ("answerable", "correct", "wrong_clause", "missed", "unanswerable", "correct_abstain", "unsupported_answer")}
    return out

def failures(rows):
    return [{"id": r["item"]["id"], "group": r["item"]["group"], "question": r["item"]["question"],
             "expected": r["item"]["gold"] or "abstain", "observed": r["result"]["clause"] or "abstained",
             "outcome": r["outcome"]} for r in rows if r["outcome"] not in ("correct", "correct_abstain")]

def fmt(n, d):
    return f"{n}/{d} ({rate(n, d):.0%})"

def rt(s, g):
    b = s["by_group"][g]
    return rate(b["correct"], b["answerable"])

def flagged(rows, qid):
    """How many wordings of one base clause were flagged (not abstained)."""
    return sum(1 for r in rows if r["item"]["qid"] == qid and not r["result"]["abstained"])

def checks_t1(s, rows):
    A, B, K = s["A: BM25, no safeguard"], s["B: v1 with cite-or-abstain"], s["keyword baseline (no AI)"]
    return [
        rate(A["totals"]["unsupported_answer"], A["totals"]["unanswerable"]) >= 0.95,
        0.50 <= rt(B, "formal") <= 0.95,
        rt(B, "typo") <= rt(B, "formal") - 0.10,
        rt(B, "plain") < rt(B, "formal"),
        rate(B["totals"]["unsupported_answer"], B["totals"]["unanswerable"]) <= 0.40,
        1 <= A["by_group"]["formal"]["wrong_clause"] <= 5,
        rt(A, "formal") >= rt(K, "formal"),
        B["fairness"]["verdict"] != "OK",
        flagged(rows["B: v1 with cite-or-abstain"], "C01") >= 2,
    ]

def checks_t2(s, rows):
    B, C, K = s["B: v1 with cite-or-abstain"], s["C: v2 after revision"], s["keyword baseline (no AI)"]
    crow = rows["C: v2 after revision"]
    return [
        rt(C, "typo") > rt(B, "typo"),
        C["totals"]["correct"] >= B["totals"]["correct"],
        C["totals"]["unsupported_answer"] <= B["totals"]["unsupported_answer"],
        0.50 <= rt(C, "formal") <= 0.90,
        C["fairness"]["impact_ratio"] >= 0.80,
        C["by_group"]["formal"]["wrong_clause"] >= 1,
        C["totals"]["correct"] >= K["totals"]["correct"],
        flagged(crow, "C02") >= 2,
        sum(flagged(crow, q) for q in ("U08", "U09", "U10", "U11")) >= 1,
    ]

def show(title, summaries):
    lines = []
    for name, s in summaries.items():
        lines.append(f"**{name}**")
        lines.append("")
        lines.append("| Group | Correct (answerable) | Wrong clause | Missed (abstained) | No-answer: abstained | No-answer: unsupported answer |")
        lines.append("|---|---|---|---|---|---|")
        for g in GROUPS:
            b = s["by_group"][g]
            lines.append(f"| {g} | {fmt(b['correct'], b['answerable'])} | {b['wrong_clause']} | {b['missed']} | "
                         f"{fmt(b['correct_abstain'], b['unanswerable'])} | {b['unsupported_answer']} |")
        f = s["fairness"]
        lines.append("")
        lines.append(f"Impact ratio {f['impact_ratio']:.2f} (lowest group {f['lowest']} = {f['rates'][f['lowest']]:.0%}, "
                     f"highest {f['highest']} = {f['rates'][f['highest']]:.0%}); Fisher exact p = {f['p']:.3f}; verdict **{f['verdict']}**.")
        lines.append("")
    return lines

def main():
    dev = build_items("dev", typo_seed=1)
    fresh = build_items("fresh", typo_seed=2)
    t1_rows = {n: run(dev, fn) for n, fn in SYSTEMS_T1.items()}
    t2_rows = {n: run(fresh, fn) for n, fn in SYSTEMS_T2.items()}
    s1 = {n: summarize(r) for n, r in t1_rows.items()}
    s2 = {n: summarize(r) for n, r in t2_rows.items()}
    ok1, ok2 = checks_t1(s1, t1_rows), checks_t2(s2, t2_rows)

    md = ["# LeaseChecker test record (fictional leases, team-written clauses)", "",
          "Predictions were written before each test was first run. Misses are kept, not fixed.",
          "All leases and clauses are synthetic. The rule notes are paraphrases that the team MUST verify against the Act.",
          "The 'plain' wording and the 'typo' noise are our imitation of how real leases and real people write.", "",
          "## Test 1: development clauses (24 base clauses x 3 wordings)", "",
          "| # | Prediction | Predicted | Observed |", "|---|---|---|---|"]
    for i, ((txt, exp), ok) in enumerate(zip(PRED_T1, ok1), 1):
        md.append(f"| {i} | {txt} | {exp} | {'HELD' if ok else 'MISS'} |")
    md += [""] + show("t1", s1)
    md += ["### Failures of system B in Test 1 (input, expected, observed, problem)", "",
           "| Item | Clause | Expected | Observed | Problem |", "|---|---|---|---|---|"]
    for x in failures(t1_rows["B: v1 with cite-or-abstain"]):
        md.append(f"| {x['id']} | {x['question']} | {x['expected']} | {x['observed']} | {x['outcome']} |")
    md += ["", "## Revision made after Test 1 (system C)", "",
           "| Observed problem in Test 1 | Change |", "|---|---|",
           "| Word endings did not match (pets / pet, fees / fee) | Light stemming |",
           "| Everyday words not in the rule notes (dog, kids, heater, fix) caused misses | Small synonym list, picked from the dev misses only; a word and its synonyms count as ONE matched word |",
           "| Typos in long words caused misses and wrong rules | Typo correction, only for words of 6+ letters (CampusAnswers lesson: 'send' became 'end') |",
           "| One weak match flagged an unrelated clause (rent amount -> end-of-term rule) | Safeguard now needs 2 different matched words; very common words do not count |", "",
           "Not changed on purpose: the score threshold (4.0, set before the first run). Short plain clauses with ONE key word (e.g. 'sublet') still abstain.", "",
           "## Test 2: fresh clauses never used to build the revision (15 base clauses x 3 wordings)", "",
           "| # | Prediction | Predicted | Observed |", "|---|---|---|---|"]
    for i, ((txt, exp), ok) in enumerate(zip(PRED_T2, ok2), 1):
        md.append(f"| {i} | {txt} | {exp} | {'HELD' if ok else 'MISS'} |")
    md += [""] + show("t2", s2)
    md += ["### Remaining failures of system C in Test 2", "",
           "| Item | Clause | Expected | Observed | Problem |", "|---|---|---|---|---|"]
    for x in failures(t2_rows["C: v2 after revision"]):
        md.append(f"| {x['id']} | {x['question']} | {x['expected']} | {x['observed']} | {x['outcome']} |")
    B2, C2 = s2["B: v1 with cite-or-abstain"], s2["C: v2 after revision"]
    md += ["", "## Numbers at a glance (Test 2, fresh)", "",
           f"- C correct on problem clauses: {fmt(C2['totals']['correct'], C2['totals']['answerable'])}; B: {fmt(B2['totals']['correct'], B2['totals']['answerable'])}.",
           f"- C unsupported flags on no-rule clauses: {fmt(C2['totals']['unsupported_answer'], C2['totals']['unanswerable'])}; B: {fmt(B2['totals']['unsupported_answer'], B2['totals']['unanswerable'])}.",
           f"- C impact ratio {C2['fairness']['impact_ratio']:.2f} (p = {C2['fairness']['p']:.2f}), verdict {C2['fairness']['verdict']}."]
    if os.path.exists("commentary.md"):
        md += ["", open("commentary.md", encoding="utf-8").read().rstrip()]
    md += ["", "## What these tests cannot show",
           "- The sets are tiny (8 to 16 clauses per group), so one clause moves a rate by 6 to 12 points and the significance test has little power.",
           "- The leases, clauses and answer key were written by the team (and this assistant). The rule notes are paraphrases that are NOT yet verified against the Act. Results describe OUR data only.",
           "- The 'plain' and 'typo' groups are imitations. Real leases and real tenants may fail differently.",
           "- The tool matches TOPICS. It cannot tell whether a clause on that topic follows the rule (the compliant clauses C01/C02 are flagged on purpose of the test).",
           "- Answers come from an offline extractive writer. A real language model could add new failures (invented text), which these tests do not cover.",
           "- 'Correct' means the right rule note was shown and its key phrase appears. It does not judge whether the legal conclusion is right."]
    open("test_record.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    json.dump({"test1": s1, "test2": s2, "pred_t1_held": ok1, "pred_t2_held": ok2}, open("results.json", "w"), indent=2)
    print("\n".join(md))


if __name__ == "__main__":
    main()
