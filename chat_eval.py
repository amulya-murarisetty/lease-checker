"""chat_eval.py - a SMALL check of the newcomer chat's retrieval (offline engine). Run: python chat_eval.py

PRACTICE questions were used to pick the chat settings (threshold 3.0, extra everyday synonyms).
FRESH questions were written AFTER that and run once. Predictions (written before the fresh run):
  - at least 6 of the 9 answerable fresh questions show the right rule note
  - at most 1 of the 5 unanswerable fresh questions gets an answer
Tiny sets, written by the same author who wrote the rules: results are optimistic. Report them as such.
"""
from pipeline import answer_question
from retrieval import CHAT_SYNONYMS, Index
from rules import all_passages

CHAT_THRESHOLD, CHAT_MIN_TERMS = 3.0, 1
PRACTICE = [("Can my landlord come into my apartment whenever he wants?", "N1"), ("How much notice does my landlord need to raise the rent?", "N2"),
            ("Can the landlord stop me from having a cat?", "N3"), ("My landlord wants a damage deposit. Is that allowed?", "N5"),
            ("What happens when my lease ends?", "N9"), ("Can I let my friend stay overnight?", "N4"), ("Can my landlord charge me a late fee?", "N6"),
            ("I want to sublet my apartment", "N8"), ("Do I get a copy of my lease?", "N11"), ("Who pays when the heater breaks?", "N7"),
            ("can my landlord refuse me because I have kids", "N10"), ("How do I get an Ontario health card?", None), ("Where can I find a job?", None),
            ("How do I open a bank account?", None), ("How do I pay my rent online?", None)]
FRESH = [("Does my landlord have to knock or warn me before coming in?", "N1"), ("Is my landlord allowed to put my rent up after only two months?", "N2"),
         ("My lease says no dogs. Can they enforce that?", "N3"), ("Can they ask me for a security deposit on top of the first month?", "N5"),
         ("Landlord says I owe a penalty for paying rent on the 5th.", "N6"), ("Am I responsible for fixing the furnace?", "N7"),
         ("Can I give my room to someone else when I move?", "N8"), ("My lease finishes in June. Do I have to leave then?", "N9"),
         ("The landlord never gave me a signed copy.", "N11"),
         ("How do I get a SIN number?", None), ("Where can I learn English for free?", None), ("Can my landlord evict me?", None),
         ("What is a good neighbourhood to live in?", None), ("How much is the average rent in Toronto?", None)]


def make_index():
    return Index(all_passages(), normalise=True, synonyms=CHAT_SYNONYMS)


def run(items, index):
    rows = []
    for q, gold in items:
        r = answer_question(q, index, threshold=CHAT_THRESHOLD, min_terms=CHAT_MIN_TERMS)
        rows.append((q, gold, r["clause"]))
    return rows


def main():
    idx = make_index()
    out = ["# Newcomer chat: small retrieval check (offline engine)", ""]
    for name, items in (("Practice (used to tune)", PRACTICE), ("Fresh (run once)", FRESH)):
        rows = run(items, idx)
        ans = [x for x in rows if x[1]]
        una = [x for x in rows if not x[1]]
        right = sum(g == got for _, g, got in ans)
        wrong = sum(got is not None and got != g for _, g, got in ans)
        missed = sum(got is None for _, g, got in ans)
        leaked = sum(got is not None for _, g, got in una)
        out += [f"## {name}", f"- answerable: right note {right}/{len(ans)}, wrong note {wrong}, abstained {missed}",
                f"- unanswerable: wrongly answered {leaked}/{len(una)}", "", "| Question | Expected | Got |", "|---|---|---|"]
        out += [f"| {q} | {g or 'abstain'} | {got or 'abstained'} |" for q, g, got in rows] + [""]
    open("chat_record.md", "w", encoding="utf-8").write("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main()
