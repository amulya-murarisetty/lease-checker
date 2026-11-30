"""clauses.py - the test set (answer key): fictional lease clauses in 3 wordings.

Each base item has:
  gold  the rule-note id the clause breaks / touches, or None if NO rule note applies
  key   words the shown rule note must contain (None when gold is None)
  formal  lease-style wording      plain  everyday wording      (both written by the team/assistant)
  typo    generated automatically from the formal text (seeded, repeatable)
  split 'dev' = used while building and fixing; 'fresh' = held out, used only after the fix.

ALL LEASES ARE FICTIONAL. The clauses were written for this project, not copied from any real lease.
Items whose id starts with 'C' are COMPLIANT clauses on a topic that has a rule note
(they follow the rule). The tool cannot judge compliance, so it is expected to flag them anyway:
that is a known limit, tested on purpose.
"""
import random

BASE = [
    # id, split, gold, key, formal, plain
    ("D01", "dev", "N1", "24 hours", "The Landlord may enter the Unit at any time without notice to inspect the premises.", "The landlord can come into my apartment any time without telling me."),
    ("D02", "dev", "N1", "24 hours", "The Tenant shall give the Landlord's agent a key and permit entry whenever the Landlord requests.", "I must let the landlord in whenever he asks, even at night."),
    ("D03", "dev", "N2", "90 days", "The Landlord may increase the monthly rent at any time on 30 days' notice.", "My rent can go up any month if the landlord tells me 30 days before."),
    ("D04", "dev", "N2", "90 days", "Rent shall increase by $100 per month effective six months after commencement of the term.", "My rent goes up by $100 after six months."),
    ("D05", "dev", "N3", "not enforceable", "The Tenant shall not keep any pets, animals or birds in the Unit.", "No pets allowed, not even a cat."),
    ("D06", "dev", "N3", "not enforceable", "A Tenant who brings a dog onto the premises shall forfeit the tenancy.", "If I get a dog I have to move out."),
    ("D07", "dev", "N4", "guests", "No more than two overnight guests are permitted, and the Tenant shall pay $20 per night per guest.", "My friends cannot sleep over, and each night costs extra."),
    ("D08", "dev", "N5", "not permitted", "The Tenant shall pay a damage deposit of $1,500 on signing, in addition to the first month's rent.", "I have to pay a $1,500 damage deposit."),
    ("D09", "dev", "N5", "not permitted", "A cleaning deposit of $300 is payable at move-in and is non-refundable.", "The landlord keeps a $300 cleaning deposit that I never get back."),
    ("D10", "dev", "N6", "penalties", "A late fee of $50 plus $10 per day shall be charged on rent received after the first of the month.", "If I pay rent late I pay a $50 fee."),
    ("D11", "dev", "N6", "penalties", "A charge of $75 applies each time the Tenant breaches any house rule.", "I pay a fine every time I break a house rule."),
    ("D12", "dev", "N7", "landlord's responsibility", "The Tenant shall be responsible for all repairs to the Unit, including the furnace and plumbing.", "I have to pay to fix the heater and the pipes."),
    ("D13", "dev", "N8", "unreasonably", "The Tenant shall not sublet or assign the tenancy under any circumstances.", "I am never allowed to sublet my room."),
    ("D14", "dev", "N9", "month to month", "This tenancy ends on August 31 and the Tenant shall vacate the Unit on that date without further notice.", "When the lease ends I must move out automatically."),
    ("D15", "dev", "N10", "protected", "This Unit is leased to adults only; the Tenant shall not permit any children to reside in the Unit.", "No kids can live in this apartment."),
    ("D16", "dev", "N11", "21 days", "The Landlord is not obliged to give the Tenant a copy of this Agreement.", "I do not get a copy of this lease."),
    # --- clauses NO rule note covers (the tool should NOT flag them) ---
    ("U01", "dev", None, None, "Rent of $1,850 is payable monthly in advance on the first day of each month.", "I pay $1,850 on the first of every month."),
    ("U02", "dev", None, None, "The Tenant shall pay for electricity, internet and cable television.", "I pay for electricity and internet."),
    ("U03", "dev", None, None, "One outdoor parking space is included with the Unit.", "I get one parking spot with the apartment."),
    ("U04", "dev", None, None, "Smoking of any substance is prohibited inside the Unit.", "No smoking inside the apartment."),
    ("U05", "dev", None, None, "The Tenant shall place garbage and recycling at the curb on Tuesday evenings.", "Garbage goes out on Tuesday night."),
    ("U06", "dev", None, None, "Post-dated cheques for twelve months shall be delivered to the Landlord on signing.", "I must give twelve cheques with future dates when I sign."),
    ("U07", "dev", None, None, "The Tenant shall maintain tenant insurance throughout the term.", "I need to carry tenant insurance."),
    ("C01", "dev", None, None, "The Landlord will give the Tenant 90 days' written notice of any rent increase on the approved form.", "The landlord has to give me 90 days written notice before raising the rent."),
    # --- fresh questions: written AFTER the revision, never used to make it ---
    ("F01", "fresh", "N1", "24 hours", "The Landlord may inspect the Unit monthly and the Tenant waives any right to notice of such inspection.", "The landlord checks my place every month and does not need to warn me."),
    ("F02", "fresh", "N2", "90 days", "Rent shall be increased each year by the amount the Landlord decides, on 15 days written notice.", "Every year the landlord raises the rent after only two weeks warning."),
    ("F03", "fresh", "N3", "not enforceable", "No cats, dogs or other animals may be kept in or brought onto the premises.", "Animals are banned in this building."),
    ("F04", "fresh", "N5", "not permitted", "The Tenant shall pay a security deposit equal to two months' rent as a guarantee against damage.", "I must pay an extra deposit in case I damage something."),
    ("F05", "fresh", "N6", "penalties", "Rent not received by the third day of the month incurs a penalty of 5% of the monthly rent.", "I am penalized 5% if my rent is not in by the third."),
    ("F06", "fresh", "N7", "landlord's responsibility", "All maintenance and repair costs for appliances and heating supplied by the Landlord are the Tenant's expense.", "Whatever breaks in this apartment, I pay for it."),
    ("F07", "fresh", "N8", "unreasonably", "Subletting is prohibited and the Landlord may refuse any assignment at its sole discretion.", "The landlord can say no to someone taking over my lease for any reason."),
    ("F08", "fresh", "N9", "month to month", "At the end of the term the Tenant must deliver vacant possession, failing which the Tenant is a trespasser.", "After the term ends I am a trespasser if I stay."),
    ("F09", "fresh", "N10", "protected", "The Tenant warrants that no person receiving social assistance shall occupy the Unit.", "Nobody who gets welfare can live here."),
    ("F10", "fresh", "N11", "21 days", "The Tenant acknowledges that only the Landlord shall retain the signed copy of this Agreement.", "Only the landlord keeps the signed lease."),
    ("U08", "fresh", None, None, "The Unit is to be used as a private residence only.", "I can only live in the apartment, not run a business."),
    ("U09", "fresh", None, None, "Laundry facilities in the basement are available from 8 a.m. to 10 p.m. daily.", "The laundry room is open from 8 in the morning to 10 at night."),
    ("U10", "fresh", None, None, "The Tenant shall keep the front steps clear of snow and ice.", "I shovel the front steps in winter."),
    ("U11", "fresh", None, None, "Quiet hours are from 11 p.m. to 7 a.m. each day.", "Be quiet between 11 at night and 7 in the morning."),
    ("C02", "fresh", None, None, "The Landlord may enter the Unit on 24 hours' written notice stating the reason, between 8 a.m. and 8 p.m., or at any time in an emergency.", "The landlord must give me 24 hours written notice and come between 8 and 8, unless there is an emergency."),
]

GROUPS = ("formal", "plain", "typo")


def add_typos(text, seed, rate=0.4):
    """Deterministic typo noise: swap, drop or double a letter in some longer words."""
    rng = random.Random(seed)
    out = []
    for w in text.split(" "):
        core = [c for c in w if c.isalpha()]
        if len(core) >= 4 and rng.random() < rate:
            i = rng.randint(1, len(w) - 2)
            op = rng.choice(["swap", "drop", "double"])
            if op == "swap":
                w = w[:i] + w[i + 1] + w[i] + w[i + 2:]
            elif op == "drop":
                w = w[:i] + w[i + 1:]
            else:
                w = w[:i] + w[i] + w[i:]
        out.append(w)
    return " ".join(out)


def build_items(split, typo_seed):
    """Every test item: one per (base clause, wording group)."""
    items = []
    for qid, sp, gold, key, formal, plain in BASE:
        if sp != split:
            continue
        texts = {"formal": formal, "plain": plain, "typo": add_typos(formal, f"{typo_seed}-{qid}")}
        for g in GROUPS:
            items.append({"id": f"{qid}-{g}", "qid": qid, "group": g, "question": texts[g], "gold": gold, "key": key})
    return items
