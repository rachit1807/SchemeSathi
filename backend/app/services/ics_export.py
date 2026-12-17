from datetime import date, datetime, timezone

from app.schemas import Scheme


def ics_text(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace("\n", "\\n")
        .replace("\r", "")
        .replace(",", "\\,")
        .replace(";", "\\;")
    )


def fold(line: str) -> str:
    parts = []
    current = ""
    for character in line:
        if len((current + character).encode("utf-8")) > 75:
            parts.append(current)
            current = " "
        current += character
    return "\r\n".join([*parts, current])


def export_calendar(schemes: list[Scheme]) -> str:
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//SchemeSathi//Deadlines//EN",
        "CALSCALE:GREGORIAN",
    ]
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for scheme in schemes:
        if not isinstance(scheme.deadline, date):
            continue
        lines.extend(
            [
                "BEGIN:VEVENT",
                f"UID:{scheme.id}-{scheme.deadline.isoformat()}@schemesathi",
                f"DTSTAMP:{timestamp}",
                f"DTSTART;VALUE=DATE:{scheme.deadline:%Y%m%d}",
                f"SUMMARY:{ics_text(scheme.name.en)} deadline",
                f"URL:{scheme.official_url}",
                "END:VEVENT",
            ]
        )
    lines.append("END:VCALENDAR")
    return "\r\n".join(fold(line) for line in lines) + "\r\n"
