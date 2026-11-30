"""rules.py - the RULE NOTES the checker compares lease clauses against.

*** READ THIS FIRST ***
These notes are the TEAM'S OWN PARAPHRASES of Ontario tenancy rules. They are NOT copied
from the law. Each note names where it came from and the date that source was read.
STATUS = "TEAM MUST VERIFY": before you put any rule in your report, open the source,
read the actual section of the Residential Tenancies Act, 2006 (RTA), and fix the note
if it is wrong or out of date. The tool is information only, not legal advice.

Rules NOT included on purpose (could not be verified in this build, so the tool must
abstain on them): post-dated cheques, the exact size limit of a rent deposit, NSF/bounced
cheque charges, evictions, rent-increase guideline percentages, and anything in condo rules.

The 'text' of a note is what the tool shows the user, so it is written in plain language.
"""

READ_DATE = "2026-11-23"

RULES = [
    {"id": "N1", "title": "Landlord entry", "key": "24 hours",
     "text": "A landlord must usually give the tenant at least 24 hours' written notice before entering the unit. "
             "The notice must give the reason for entry and a time between 8 a.m. and 8 p.m. "
             "Entry without notice is allowed in an emergency. A clause that lets the landlord come in at any time, "
             "without notice, goes against this rule.",
     "source": "LTB Interpretation Guideline 19 (landlord's right of entry); ontario.ca 'Rental housing offences' (RTA ss. 26-27)"},
    {"id": "N2", "title": "Rent increases", "key": "90 days",
     "text": "A landlord must give at least 90 days' written notice of a rent increase, on the approved Landlord and Tenant Board form. "
             "In most cases rent can only go up if at least 12 months have passed since the tenant moved in or since the last increase.",
     "source": "ontario.ca 'Residential rent increases'; LTB 'Guide to the Residential Tenancies Act'"},
    {"id": "N3", "title": "Pets and animals", "key": "not enforceable",
     "text": "A 'no pets' clause in a residential lease, such as a ban on cats, dogs or other animals, is not enforceable. "
             "(Condominium rules and serious harm such as damage are handled separately. TEAM: check the exceptions.)",
     "source": "Ontario Standard Form of Lease guide (additional terms that are not allowed)"},
    {"id": "N4", "title": "Guests and occupants", "key": "guests",
     "text": "A lease cannot ban or limit overnight guests, and cannot charge a fee for guests or visitors staying over.",
     "source": "Ontario Standard Form of Lease guide (additional terms that are not allowed)"},
    {"id": "N5", "title": "Deposits", "key": "not permitted",
     "text": "A landlord may ask for a rent deposit, but other deposits, such as a damage deposit, security deposit or cleaning deposit, "
             "are not permitted in a lease. (TEAM: confirm the maximum rent deposit in the Act; it is not stated here.)",
     "source": "Ontario Standard Form of Lease guide (deposits; additional terms that are not allowed)"},
    {"id": "N6", "title": "Fees and penalties", "key": "penalties",
     "text": "A lease cannot add its own fees or penalties, for example a charge for late rent or a fine for breaking a house rule.",
     "source": "Ontario Standard Form of Lease guide (additional terms that are not allowed)"},
    {"id": "N7", "title": "Repairs", "key": "landlord's responsibility",
     "text": "A clause that makes the tenant pay for repairs, maintenance or heating and plumbing equipment that is the landlord's "
             "responsibility is not allowed. A tenant can still be responsible for damage the tenant or guests cause beyond normal wear and tear.",
     "source": "Ontario Standard Form of Lease guide (additional terms that are not allowed; tenant liability for undue damage)"},
    {"id": "N8", "title": "Subletting and assigning", "key": "unreasonably",
     "text": "A tenant may ask to sublet or assign the tenancy to someone else. The landlord cannot unreasonably refuse consent, "
             "so a clause that bans subletting or lets the landlord refuse for any reason does not match this rule.",
     "source": "Ontario Standard Form of Lease guide (assignment and subletting)"},
    {"id": "N9", "title": "End of a fixed term", "key": "month to month",
     "text": "A tenancy does not end automatically when the fixed term ends. Unless proper notice is given, the tenancy continues month to month, "
             "so a clause saying the tenant must move out on the last day of the term, without notice, is not enforceable on its own.",
     "source": "Ontario Standard Form of Lease guide (end of the term); LTB tenant information (TEAM: confirm in the RTA)"},
    {"id": "N10", "title": "Discrimination", "key": "protected",
     "text": "A landlord cannot refuse or end a tenancy because of a protected ground such as family status, age, race, disability or receiving "
             "social assistance. A clause that bars children or a protected group is not allowed. (TEAM: confirm the list in the Human Rights Code.)",
     "source": "Ontario Standard Form of Lease guide (discrimination statement); Human Rights Code (not read in this build)"},
    {"id": "N11", "title": "Copy of the lease", "key": "21 days",
     "text": "A landlord must give the tenant a copy of the signed written lease within 21 days after the tenant signs it and gives it to the landlord. "
             "A clause saying the tenant gets no copy goes against this rule.",
     "source": "LTB 'Guide to the Residential Tenancies Act'"},
]


def all_passages():
    """Shape the retriever expects: id, policy_id, title, text."""
    return [{"id": r["id"], "policy_id": r["id"], "title": r["title"], "text": r["text"]} for r in RULES]


def rule(rid):
    return next(r for r in RULES if r["id"] == rid)
