"""chat.py - small helpers for the newcomer chat: greetings, help contacts, suggested questions."""
import re

QA_THRESHOLD, QA_MIN_TERMS = 3.0, 1       # revision D from harness_qa.py (questions are short)

# From ontario.ca 'Residential rent increases' (Landlord and Tenant Board contact details). TEAM: re-check before presenting.
LTB_PHONE, LTB_TOLL_FREE, LTB_EMAIL = "416-645-8080", "1-888-332-3234", "ltb@ontario.ca"

SUGGESTED = ["How much notice must my landlord give before entering?",
             "Can my landlord raise my rent whenever he wants?",
             "Can my landlord stop me from having a pet?",
             "Is a damage deposit allowed?",
             "Do I have to move out when my lease ends?"]

HELP_TEXT = (f"I can't find a verified rule for that, so I won't guess. For help you can contact the Landlord and Tenant Board: "
             f"{LTB_PHONE} (toll-free {LTB_TOLL_FREE}) or {LTB_EMAIL}, or a community legal clinic.")

GREETING = re.compile(r"^\s*(hi|hello|hey|good (morning|afternoon|evening)|thanks?|thank you|bye)\b[\s!.?]*$", re.I)


def smalltalk(text):
    """A friendly reply for greetings and thanks, else None."""
    if not GREETING.match(text or ""):
        return None
    if re.search(r"thank|bye", text, re.I):
        return "You're welcome! Ask me anything else about renting in Ontario."
    return ("Hi! I'm a guide to Ontario tenant rules. Ask me a question in your own words, for example "
            "\"Can my landlord come in without telling me?\" I give general information, not legal advice.")


def public_text(t):
    """Hide internal 'TEAM: verify...' notes from public screens (they stay in rules.py for the team)."""
    t = re.sub(r"\s*\(TEAM:[^)]*\)", "", t or "")
    t = re.sub(r"\s*TEAM:[^)]*\)", ")", t)
    return t
