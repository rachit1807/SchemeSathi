from typing import Literal

from app.schemas import Criterion, Group, Profile

Outcome = Literal["met", "unmet", "unknown"]


def criterion_status(rule: Criterion, profile: dict) -> Outcome:
    actual = (
        profile.get("source_checks", {}).get(rule.check_key)
        if rule.check_key
        else profile.get(rule.field)
    )
    expected = rule.value
    if actual is None:
        return "unknown"
    match rule.op:
        case "exists":
            passed = True
        case "eq":
            passed = actual == expected
        case "in":
            passed = actual in expected
        case "not_in":
            passed = actual not in expected
        case "between":
            passed = expected[0] <= actual <= expected[1]
        case "gte":
            passed = actual >= expected
        case "gt":
            passed = actual > expected
        case "lte":
            passed = actual <= expected
    return "met" if passed else "unmet"


def evaluate_group(group: Group, profile: dict) -> tuple[Outcome, dict, float]:
    children = []
    scores = []
    outcomes = []
    for rule in group.rules:
        if isinstance(rule, Group):
            status, node, score = evaluate_group(rule, profile)
        else:
            status = criterion_status(rule, profile)
            node = {"field": rule.field, "label": rule.label, "status": status}
            if rule.check_key:
                node["check_key"] = rule.check_key
            score = 1.0 if status == "met" else 0.0
        children.append(node)
        outcomes.append(status)
        scores.append(score)
    if group.operator == "and":
        status = (
            "unmet"
            if "unmet" in outcomes
            else ("unknown" if "unknown" in outcomes else "met")
        )
        score = sum(scores) / len(scores)
    else:
        status = (
            "met"
            if "met" in outcomes
            else ("unknown" if "unknown" in outcomes else "unmet")
        )
        score = max(scores)
    return (
        status,
        {"operator": group.operator, "status": status, "rules": children},
        score,
    )


def evaluate(group: Group, profile: Profile) -> dict:
    status, breakdown, score = evaluate_group(
        group, profile.model_dump(exclude_none=True)
    )
    if status == "unmet":
        result = "not-eligible"
    elif status == "met":
        result = "eligible"
    else:
        result = "likely-eligible" if score >= 0.5 else "need-more-info"
    return {"status": result, "score": round(score * 100), "breakdown": breakdown}
