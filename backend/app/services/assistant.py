import re
from datetime import date

from app.schemas import Scheme
from app.services.deadlines import deadline_status, india_today
from app.services.profile_extractor import extract
from app.services.search import search, tokens

OFFICIAL_DIRECTORY = "https://www.myscheme.gov.in/"
UNKNOWN = {
    "en": "I couldn't find a supported answer in the SchemeSathi catalog. Check the official myScheme directory.",
    "hi": "इस सवाल का उत्तर योजना सूची में नहीं मिला। आधिकारिक माईस्कीम निर्देशिका देखें।",
}


def respond(
    query: str, lang: str, schemes: list[Scheme], selected: Scheme | None = None
) -> dict:
    lower = query.lower()
    documents = bool(re.search(r"documents?|paperwork|दस्तावेज़|दस्तावेज|कागज़", lower))
    application = bool(
        re.search(r"how to apply|application steps|आवेदन कैसे|आवेदन प्रक्रिया", lower)
    )
    benefits = bool(re.search(r"benefits?|how much|लाभ|कितना", lower))
    opening = bool(re.search(r"\bopen\b|deadline|last date|अंतिम तिथि|खुल", lower))
    discovery = bool(
        re.search(r"\bwhich\b|\bfind\b|\bshow\b|\bsearch\b|कौन|बताओ|खोज", lower)
    )
    profile = extract(query)
    if profile.state:
        schemes = [
            row for row in schemes if not row.state or row.state == profile.state
        ]
    if not selected and re.search(r"scholarships?|छात्रवृत्ति", lower):
        schemes = [row for row in schemes if "scholarship" in row.categories]
    if selected and (documents or application or benefits or opening):
        matches = [selected]
    elif (
        discovery
        or documents
        or application
        or benefits
        or opening
        or len(tokens(query)) <= 4
    ):
        matches = search(query, schemes, semantic=False)
    else:
        matches = []
    if (
        opening
        and not selected
        and not re.search(r"deadline|last date|अंतिम तिथि", lower)
    ):
        matches = [
            row
            for row in matches
            if deadline_status(row, india_today())
            in {"open", "closing-soon", "always-open"}
        ]
    if not matches:
        return {
            "answer": UNKNOWN[lang],
            "sources": [],
            "official_directory": OFFICIAL_DIRECTORY,
        }
    answers = []
    sources = []
    for scheme in matches[:3]:
        text = getattr(scheme.summary, lang)
        if documents:
            text = (
                "; ".join(
                    getattr(document.label, lang) for document in scheme.documents
                )
                or UNKNOWN[lang]
            )
        elif application:
            text = " ".join(getattr(step, lang) for step in scheme.steps)
        elif benefits:
            text = getattr(scheme.benefits, lang)
        elif opening:
            window = deadline_status(scheme, india_today())
            if isinstance(scheme.deadline, date) and window != "verify-at-source":
                if window == "closed":
                    text = (
                        f"The listed applicant window closed on {scheme.deadline}. Check the official portal for an updated cycle."
                        if lang == "en"
                        else f"सूचीबद्ध आवेदन अवधि {scheme.deadline} को बंद हुई। नया सत्र सरकारी पोर्टल पर देखें।"
                    )
                else:
                    text = (
                        f"The published applicant deadline is {scheme.deadline}."
                        if lang == "en"
                        else f"प्रकाशित आवेदन की अंतिम तिथि {scheme.deadline} है।"
                    )
            else:
                text = (
                    "Check the official portal for the current window."
                    if lang == "en"
                    else "वर्तमान आवेदन अवधि आधिकारिक पोर्टल पर देखें।"
                )
        name = getattr(scheme.name, lang)
        answers.append(f"{name} — {text}")
        sources.append({"id": scheme.id, "name": name, "url": scheme.official_url})
    return {
        "answer": "\n\n".join(answers),
        "sources": sources,
        "official_directory": OFFICIAL_DIRECTORY,
    }
