"""harness_qa.py - test record for the newcomer CHAT assistant (questions instead of lease clauses).

Run:  python harness_qa.py     Writes test_record_qa.md and results_qa.json
Rules: predictions_qa_T1.txt and predictions_qa_T2.txt were written BEFORE the runs they refer to.
Test 1 = dev questions, system C (the clause-checker settings). Revision D = lower threshold for short questions.
Test 2 = fresh questions, C vs D vs the plain keyword baseline.
Everything is on FICTIONAL, team-written questions; 'plain' wording is OUR imitation of newcomer-style English.
"""
import json

import harness as H
import qa_questions as Q
from metrics import rate
from pipeline import answer_question

QA_THRESHOLD, QA_MIN_TERMS = 3.0, 1      # revision D (see predictions_qa_T2.txt)


def sys_a(q): return answer_question(q, H.INDEX_V2, safeguard=False)
def sys_c(q): return answer_question(q, H.INDEX_V2, safeguard=True, min_terms=2)
def sys_d(q): return answer_question(q, H.INDEX_V2, safeguard=True, min_terms=QA_MIN_TERMS, threshold=QA_THRESHOLD)


def checks_t1(s):
    A, C, K = s["A: BM25, no safeguard"], s["C: v2 with cite-or-abstain"], s["keyword baseline (no AI)"]
    return [0.5 <= H.rt(C, "formal") <= 0.9, H.rt(C, "plain") < H.rt(C, "formal"), H.rt(C, "typo") <= H.rt(C, "formal") - 0.10,
            rate(C["totals"]["unsupported_answer"], C["totals"]["unanswerable"]) <= 0.40,
            rate(A["totals"]["unsupported_answer"], A["totals"]["unanswerable"]) >= 0.95,
            C["totals"]["correct"] < K["totals"]["correct"], C["fairness"]["impact_ratio"] < 0.80]


def checks_t2(s, rows):
    C, D, K = s["C: before revision"], s["D: after revision"], s["keyword baseline (no AI)"]
    return [D["totals"]["correct"] > C["totals"]["correct"], D["totals"]["unsupported_answer"] <= 3,
            D["totals"]["wrong_clause"] >= 1, D["fairness"]["impact_ratio"] < 0.80, H.rt(D, "plain") < H.rt(D, "formal"),
            H.flagged(rows["D: after revision"], "X07") >= 1, D["totals"]["correct"] >= K["totals"]["correct"]]


def main():
    dev, fresh = Q.build_items("dev", 1), Q.build_items("fresh", 2)
    S1 = {"keyword baseline (no AI)": H.sys_keyword, "A: BM25, no safeguard": sys_a, "C: v2 with cite-or-abstain": sys_c}
    S2 = {"keyword baseline (no AI)": H.sys_keyword, "C: before revision": sys_c, "D: after revision": sys_d}
    r1 = {n: H.run(dev, f) for n, f in S1.items()}
    r2 = {n: H.run(fresh, f) for n, f in S2.items()}
    s1 = {n: H.summarize(r) for n, r in r1.items()}
    s2 = {n: H.summarize(r) for n, r in r2.items()}
    ok1, ok2 = checks_t1(s1), checks_t2(s2, r2)
    p1 = [l for l in open("predictions_qa_T1.txt", encoding="utf-8").read().splitlines() if l.startswith("P")]
    p2 = [l for l in open("predictions_qa_T2.txt", encoding="utf-8").read().splitlines() if l.startswith("P")]
    md = ["# Newcomer chat assistant: test record (fictional, team-written questions)", "",
          "Predictions were written before each run and are not edited. Misses are kept.",
          "'plain' = our imitation of newcomer-style English, not real data. Rule notes are unverified paraphrases.", "",
          "## Test 1: development questions (16 base questions x 3 wordings)", "", "| Prediction | Observed |", "|---|---|"]
    md += [f"| {p} | {'HELD' if ok else 'MISS'} |" for p, ok in zip(p1, ok1)]
    md += [""] + H.show("t1", s1)
    md += ["### Failures of system C in Test 1", "", "| Item | Question | Expected | Observed | Problem |", "|---|---|---|---|---|"]
    md += [f"| {x['id']} | {x['question']} | {x['expected']} | {x['observed']} | {x['outcome']} |" for x in H.failures(r1["C: v2 with cite-or-abstain"])]
    md += ["", "## Revision D (the one change made because of Test 1)", "",
           "Problem seen: 13 of 36 answerable dev questions were refused (missed), mostly short or newcomer-style questions, because the clause-checker's score threshold (4.0) and 2-word rule are too strict for short questions.",
           f"Change: for questions only, threshold {QA_THRESHOLD} and {QA_MIN_TERMS} matched word. Chosen on the dev questions as the value where refusals dropped most before wrong answers rose (at 2.0 unsupported answers tripled). Clause checking is unchanged.", "",
           "## Test 2: fresh questions (9 base questions x 3 wordings)", "", "| Prediction | Observed |", "|---|---|"]
    md += [f"| {p} | {'HELD' if ok else 'MISS'} |" for p, ok in zip(p2, ok2)]
    md += [""] + H.show("t2", s2)
    md += ["### Remaining failures of system D in Test 2", "", "| Item | Question | Expected | Observed | Problem |", "|---|---|---|---|---|"]
    md += [f"| {x['id']} | {x['question']} | {x['expected']} | {x['observed']} | {x['outcome']} |" for x in H.failures(r2["D: after revision"])]
    import os
    if os.path.exists("commentary_qa.md"):
        md += ["", open("commentary_qa.md", encoding="utf-8").read().rstrip()]
    md += ["", "## What these tests cannot show",
           "- Tiny sets (4 to 12 questions per group): one question moves a rate by 8 to 25 points.",
           "- Questions, answer key and rule notes were written by us; vocabulary overlaps, so results are optimistic.",
           "- 'Plain' and 'typo' groups imitate real users. Real newcomers write in many languages; the tool only handles English.",
           "- Offline mode copies a rule note; it does not hold a conversation. A language model is not measured here.",
           "- 'Correct' means the right note was shown, not that the legal answer is right for a person's situation."]
    open("test_record_qa.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    json.dump({"test1": s1, "test2": s2, "pred_t1_held": ok1, "pred_t2_held": ok2}, open("results_qa.json", "w"), indent=2)
    print("\n".join(md))


if __name__ == "__main__":
    main()
