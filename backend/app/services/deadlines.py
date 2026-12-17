from datetime import date, datetime
from zoneinfo import ZoneInfo

from app.schemas import Scheme


def india_today() -> date:
    return datetime.now(ZoneInfo("Asia/Kolkata")).date()


def deadline_status(scheme: Scheme, today: date) -> str:
    if (
        scheme.status == "closed"
        or isinstance(scheme.deadline, date)
        and scheme.deadline < today
    ):
        return "closed"
    if scheme.start_date and scheme.start_date > today or scheme.status == "upcoming":
        return "upcoming"
    if scheme.status == "verify-at-source":
        return "verify-at-source"
    if scheme.deadline == "always-open":
        return "always-open"
    if isinstance(scheme.deadline, date):
        return "closing-soon" if (scheme.deadline - today).days <= 7 else "open"
    return "verify-at-source"


def reminders(schemes: list[Scheme], today: date) -> list[dict]:
    result = []
    for scheme in schemes:
        if deadline_status(scheme, today) not in {
            "open",
            "closing-soon",
        } or not isinstance(scheme.deadline, date):
            continue
        days = (scheme.deadline - today).days
        if days in {1, 3, 7}:
            result.append(
                {
                    "id": scheme.id,
                    "name": scheme.name,
                    "days": days,
                    "deadline": scheme.deadline,
                }
            )
    return sorted(result, key=lambda row: row["days"])
