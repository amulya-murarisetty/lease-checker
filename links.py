"""links.py - official Ontario pages for each rule, shown on the website so a visitor can check us.

'status' says how WE confirmed the link, and the site shows it honestly:
  read   = the page or PDF was opened and read while building this site
  search = the page appeared in an official search result but was not opened in full
Nothing here changes the rule text used for matching (rules.py is untouched).
"""

OFFICIAL = {
    "std_pdf": {"label": "Ontario standard lease guide (PDF)", "status": "read",
                "url": "https://files.ontario.ca/standard_lease_guide_-_english/Standard%20Lease%20Guide%20-%20ENGLISH.PDF"},
    "std_page": {"label": "Guide to Ontario's standard lease (ontario.ca)", "status": "read",
                 "url": "https://ontario.ca/page/guide-ontarios-standard-lease"},
    "entry": {"label": "LTB guideline: landlord's right of entry", "status": "search",
              "url": "https://tribunalsontario.ca/documents/ltb/Interpretation%20Guidelines/19%20-%20The%20Landlords%20Right%20of%20Entry%20into%20a%20Rental%20Unit.html"},
    "offences": {"label": "Rental housing offences (ontario.ca)", "status": "search",
                 "url": "https://www.ontario.ca/page/rental-housing-offences"},
    "rent": {"label": "Residential rent increases (ontario.ca)", "status": "search",
             "url": "https://ontario.ca/page/residential-rent-increases"},
    "ltb_guide": {"label": "LTB: A Guide to the Residential Tenancies Act", "status": "search",
                  "url": "https://tribunalsontario.ca/documents/ltb/Brochures/A%20Guide%20to%20the%20Residential%20Tenancies%20Act.html"},
    "rta": {"label": "Residential Tenancies Act, 2006 (full law)", "status": "search",
            "url": "https://www.ontario.ca/laws/statute/06r17"},
}

# which official pages back each rule note
BY_RULE = {
    "N1": ["entry", "std_pdf", "offences"],
    "N2": ["rent", "std_pdf", "ltb_guide"],
    "N3": ["std_page", "std_pdf"],
    "N4": ["std_page", "std_pdf"],
    "N5": ["std_pdf", "std_page"],
    "N6": ["std_pdf", "std_page"],
    "N7": ["std_pdf", "std_page"],
    "N8": ["std_pdf"],
    "N9": ["std_pdf", "ltb_guide"],
    "N10": ["rta"],
    "N11": ["std_pdf", "ltb_guide"],
}

# True = the statement was found in the official standard lease guide while building the site.
CONFIRMED = {rid: True for rid in BY_RULE}
CONFIRMED["N10"] = False       # discrimination: not confirmed from the guide in this build

# Extra plain-language detail from the official guide (our paraphrase), shown under "What the official guide adds".
DETAIL = {
    "N1": "Notice is not needed in an emergency, when the tenant agrees, when the lease sets out cleaning the landlord does, "
          "or, near the end of a tenancy, to show the unit to someone who may rent it (the landlord must make a reasonable effort to tell you).",
    "N2": "Increases are generally limited to once every 12 months and are capped by a yearly guideline unless the Landlord and Tenant Board approves more. "
          "The percentage changes each year, so this site does not state it: use the official page.",
    "N3": "Condominium rules can still restrict certain pets, and the landlord can require you to follow them.",
    "N4": "Terms that ban guests, roommates or extra occupants are described as unenforceable.",
    "N5": "The guide describes a rent deposit for the last month, limited to one month's rent (or one rental period), with yearly interest paid to the tenant. "
          "It also describes a refundable key deposit. Damage deposits and pet deposits are listed as not allowed.",
    "N6": "The standard lease allows an administrative charge for returned cheques, but lists damage or pet deposits and interest on rent arrears as not permitted. "
          "This site does not state the amount of any charge.",
    "N7": "The landlord maintains the unit. The tenant repairs damage they or their guests cause and keeps the unit reasonably clean.",
    "N8": "The landlord cannot withhold consent arbitrarily or unreasonably. Assigning (a new person replaces you) is different from subletting (you leave for a time and can return).",
    "N9": "The tenancy carries on under the same terms after a fixed term. A tenant who wants to leave must give at least 60 days' notice, "
          "effective no earlier than the last day of the term.",
    "N10": "We could not confirm the details of this rule from the standard lease guide while building the site, so we link to the law itself. "
           "Please read it there or ask the Landlord and Tenant Board.",
    "N11": "The landlord must give you a copy within 21 days after you sign.",
}

CATEGORY = {"N1": "Your home", "N2": "Rent", "N3": "Your home", "N4": "Your home", "N5": "Money", "N6": "Money",
            "N7": "Repairs", "N8": "Moving", "N9": "Moving", "N10": "Your rights", "N11": "Paperwork"}
PLAIN_TITLE = {"N1": "When can my landlord come in?", "N2": "Rent increases", "N3": "Can I have a pet?", "N4": "Guests staying over",
               "N5": "Deposits", "N6": "Fees and fines", "N7": "Who pays for repairs?", "N8": "Subletting and moving out early",
               "N9": "When my lease ends", "N10": "Discrimination", "N11": "Your copy of the lease"}


def links_for(rid):
    return [dict(OFFICIAL[k], key=k) for k in BY_RULE.get(rid, [])]
