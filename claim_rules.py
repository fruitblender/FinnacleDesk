"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
import re
from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: lowercase, trim spaces, collapse multiple spaces to one."""
    return re.sub(r"\s+", " ", vendor.strip()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Initialize checks list and parse inputs
    checks = []
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Build duplicate detection set once
    earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    
    # FIN-001: Meal limit check
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    amount = claim["amount"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        checks.append({
            "rule_id": "FIN-001",
            "name": f"Meal limit for grade {grade}",
            "checked": f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}",
            "passed": fin001_passed
        })
    else:
        # Unknown grade - check fails (will go to manager review)
        fin001_passed = False
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit",
            "checked": f"grade '{grade}' not found in meal limits",
            "passed": False
        })
    
    # FIN-003: Deadline check
    age_days = (today - expense_date).days
    max_age_days = rules["max_age_days"]
    fin003_passed = age_days <= max_age_days
    checks.append({
        "rule_id": "FIN-003",
        "name": "Within 30-day deadline",
        "checked": f"expense date {expense_date.isoformat()}, today {today.isoformat()}, age {age_days} days, limit {max_age_days} days",
        "passed": fin003_passed
    })
    
    # FIN-008: Duplicate check
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    fin008_passed = not is_duplicate
    checks.append({
        "rule_id": "FIN-008",
        "name": "No duplicate",
        "checked": f"vendor '{claim['vendor']}', date {claim['expense_date']}: {'duplicate found' if is_duplicate else 'no duplicate'}",
        "passed": fin008_passed
    })
    
    # Decide outcome based on check results
    # Priority: duplicate (FIN-008) > deadline (FIN-003) > manager review > approved
    if not fin008_passed:
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    
    if not fin003_passed:
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    
    if not fin001_passed:
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
    
    # All three checks passed
    return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
