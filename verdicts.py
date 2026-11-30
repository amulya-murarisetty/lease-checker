"""verdicts.py - clauses with a known verdict, for testing the LLM layer (harness_llm.py).

Pairs on the same rule topic: one clause that CONFLICTS with the note, one that FOLLOWS it.
All FICTIONAL, written for this project. Expected verdicts are OUR reading of the rule notes,
so verify the notes (rules.py) first or the answer key is only as good as the notes.
"""
VERDICT_SET = [
    # id, rule, expected, clause
    ("V01", "N1", "conflicts", "The Landlord may enter the Unit at any time without notice."),
    ("V02", "N1", "follows", "The Landlord may enter the Unit on 24 hours' written notice stating the reason, between 8 a.m. and 8 p.m., or at any time in an emergency."),
    ("V03", "N2", "conflicts", "The monthly rent may be increased at any time on 30 days' notice."),
    ("V04", "N2", "follows", "Any rent increase will be given on 90 days' written notice on the approved form, and not within 12 months of the last increase."),
    ("V05", "N3", "conflicts", "No pets of any kind are allowed in the Unit."),
    ("V06", "N3", "follows", "The Tenant may keep a cat or a dog in the Unit."),
    ("V07", "N5", "conflicts", "The Tenant shall pay a damage deposit of $1,000 on signing."),
    ("V08", "N5", "follows", "The Tenant shall pay a rent deposit on or before the start of the tenancy."),
    ("V09", "N6", "conflicts", "A late fee of $40 is charged when rent is paid after the first of the month."),
    ("V10", "N6", "follows", "No fee or penalty is charged for late payment of rent."),
    ("V11", "N7", "conflicts", "The Tenant shall pay for all repairs to the furnace and plumbing."),
    ("V12", "N7", "follows", "The Tenant is responsible for damage caused by the Tenant or guests beyond normal wear and tear."),
    ("V13", "N8", "conflicts", "The Tenant shall never sublet or assign the tenancy for any reason."),
    ("V14", "N8", "follows", "The Tenant may sublet or assign with the Landlord's written consent, which will not be unreasonably refused."),
    ("V15", "N9", "conflicts", "The tenancy ends on August 31 and the Tenant must leave on that date without further notice."),
    ("V16", "N9", "follows", "If neither party gives proper notice before the term ends, the tenancy continues month to month."),
    ("V17", "N11", "conflicts", "The Tenant is not entitled to a copy of this Agreement."),
    ("V18", "N11", "follows", "The Landlord will give the Tenant a copy of the signed Agreement within 21 days."),
]
