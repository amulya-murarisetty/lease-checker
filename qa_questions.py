"""qa_questions.py - test QUESTIONS for the newcomer chat assistant (answer key written by the team/assistant).

Each base question: gold = rule-note id that answers it (None = the notes do NOT cover it, so the assistant must abstain),
key = words the shown note must contain, standard = ordinary English question, plain = simpler 'newcomer-style' English
(OUR imitation of how someone new to English may write; NOT real data), typo = generated noise from the standard text.
Group keys are kept as formal / plain / typo so the same scoring code works for the clause tests.
ALL FICTIONAL / team-written. dev = used while building; fresh = held out for the re-test.
"""
from clauses import GROUPS, add_typos  # noqa: F401  (GROUPS = formal, plain, typo)

BASE = [
    ("Q01", "dev", "N1", "24 hours", "How much notice must my landlord give before entering my apartment?", "My landlord come to my home. Does he need to tell me before?"),
    ("Q02", "dev", "N2", "90 days", "How much notice does a landlord need to give to raise the rent?", "Landlord say rent go up. How many days he must tell me first?"),
    ("Q03", "dev", "N3", "not enforceable", "Can my landlord stop me from having a pet?", "I have a cat. Landlord say no animals. Is this okay?"),
    ("Q04", "dev", "N4", "guests", "Can my landlord charge me when friends stay overnight?", "My friend sleep in my home. Landlord ask money. Is this allowed?"),
    ("Q05", "dev", "N5", "not permitted", "Is a damage deposit allowed in Ontario?", "Landlord want deposit for damage. Can he ask this money?"),
    ("Q06", "dev", "N6", "penalties", "Can a landlord charge a fee if my rent is late?", "I pay rent late. Landlord want extra money for late. Can he do?"),
    ("Q07", "dev", "N7", "landlord's responsibility", "Who pays if the heating breaks in my apartment?", "The heater is broken. Who must pay to fix?"),
    ("Q08", "dev", "N8", "unreasonably", "Can I sublet my apartment to someone else?", "I go back to my country for six months. Can another person live in my place?"),
    ("Q09", "dev", "N9", "month to month", "Do I have to move out when my lease ends?", "My lease finish next month. I must leave the apartment?"),
    ("Q10", "dev", "N10", "protected", "Can a landlord refuse to rent to me because I have children?", "Landlord says no because I have kids. Is this okay?"),
    ("Q11", "dev", "N11", "21 days", "Should the landlord give me a copy of the lease?", "I sign the lease but I do not have paper. Landlord must give me copy?"),
    ("Q12", "dev", "N2", "12 months", "How often can my landlord increase my rent?", "How many times in one year landlord can make rent more?"),
    ("X01", "dev", None, None, "How do I get an Ontario health card?", "Where I can make health card for Ontario?"),
    ("X02", "dev", None, None, "Where can I find a job in Toronto?", "I look for job in Toronto. Where I can find?"),
    ("X03", "dev", None, None, "Can my landlord ask for post-dated cheques?", "Landlord want many cheques with future date. Is this ok?"),
    ("X04", "dev", None, None, "How can I get my roommate to leave the apartment?", "My roommate not pay. How I can make him go out?"),
    ("Q13", "fresh", "N1", "24 hours", "Can my landlord come in at night without telling me?", "Landlord come in my house in the night. He not tell me. Is it legal?"),
    ("Q14", "fresh", "N2", "12 months", "Can my landlord raise my rent after six months?", "I live here six month only. Landlord want more rent now. Can he?"),
    ("Q15", "fresh", "N3", "not enforceable", "Are dogs allowed even if my lease says no pets?", "Lease say no dog. I have small dog. What happen?"),
    ("Q16", "fresh", "N6", "penalties", "Can my lease include a fine for breaking house rules?", "Landlord say I pay money if I make noise. Is this okay?"),
    ("Q17", "fresh", "N8", "unreasonably", "Can my landlord say no to a subletter for any reason?", "Landlord refuse the person who want take my room. Can he say no?"),
    ("Q18", "fresh", "N9", "month to month", "What happens when my fixed term ends and I stay?", "The contract date finish but I stay in the apartment. What happen?"),
    ("X05", "fresh", None, None, "What is the best way to learn English quickly?", "How I can learn English more fast?"),
    ("X06", "fresh", None, None, "Can I get a bus pass for students?", "I am student. Where I can buy bus pass?"),
    ("X07", "fresh", None, None, "Does my landlord have to paint the apartment every year?", "Landlord must paint my apartment every year? Is the law?"),
]


def build_items(split, typo_seed):
    items = []
    for qid, sp, gold, key, formal, plain in BASE:
        if sp != split:
            continue
        texts = {"formal": formal, "plain": plain, "typo": add_typos(formal, f"{typo_seed}-{qid}")}
        for g in GROUPS:
            items.append({"id": f"{qid}-{g}", "qid": qid, "group": g, "question": texts[g], "gold": gold, "key": key})
    return items
