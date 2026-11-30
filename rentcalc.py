"""rentcalc.py - rent increase date check. Plain date arithmetic, NO AI.

Rules used (from ontario.ca 'Residential rent increases' and the LTB guide; TEAM: verify):
  - at least 90 days' written notice, on the approved form
  - in most cases at least 12 months since the tenant moved in or since the last increase
Exceptions exist (for example some newer or special units), so this is a first check only.
"""
import calendar
from datetime import date, timedelta


def add_months(d, n):
    m = d.month - 1 + n
    y, mo = d.year + m // 12, m % 12 + 1
    return date(y, mo, min(d.day, calendar.monthrange(y, mo)[1]))


def earliest_increase(last_change, notice_given):
    """last_change = move-in date or date of the last increase. Returns earliest start date and why."""
    by_12_months = add_months(last_change, 12)
    by_notice = notice_given + timedelta(days=90)
    start = max(by_12_months, by_notice)
    why = "12 months after your move-in or last increase" if by_12_months >= by_notice else "90 days after the notice"
    return {"earliest": start, "after_12_months": by_12_months, "after_notice": by_notice, "binding_rule": why}


def check(last_change, notice_given, proposed_start):
    r = earliest_increase(last_change, notice_given)
    r["ok"] = proposed_start >= r["earliest"]
    r["days_early"] = max(0, (r["earliest"] - proposed_start).days)
    return r


def new_rent(current, percent):
    return round(current * (1 + percent / 100), 2)
