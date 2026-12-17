import re

from app.schemas import Profile
from app.services.catalog import load_json
from app.services.privacy import normalize

STATES = load_json("states")
OCCUPATIONS = {
    "student": ("student", "studying", "छात्र", "छात्रा", "विद्यार्थी"),
    "farmer": ("farmer", "किसान", "खेती"),
    "homemaker": ("homemaker", "गृहिणी"),
    "unemployed": ("unemployed", "बेरोज़गार", "बेरोजगार"),
    "worker": ("worker", "मज़दूर", "मजदूर"),
    "entrepreneur": ("entrepreneur", "उद्यमी"),
    "self-employed": ("self-employed", "स्वरोज़गार", "स्वरोजगार"),
    "senior citizen": ("senior citizen", "वरिष्ठ नागरिक"),
}
ALIASES = {
    "up": "Uttar Pradesh",
    "u.p.": "Uttar Pradesh",
    "यूपी": "Uttar Pradesh",
    "नई दिल्ली": "Delhi",
}
AMOUNT = r"(\d+(?:\.\d+)?)(?:\s*(lakhs?|lacs?|लाख|हज़ार|हजार|thousand|k|करोड़|crore))?"
INCOME = re.compile(r"(?:income|आय|आमदनी)\s*(?:of|is|:|₹|rs\.?|रु\.?|है|\s)*" + AMOUNT)
HINDI_INCOME = re.compile(
    AMOUNT + r"\s*(?:रुपये\s*)?(?:की\s*)?(?:वार्षिक\s*)?(?:आय|आमदनी)"
)
MULTIPLIERS = {
    "lakh": 100000,
    "lakhs": 100000,
    "lac": 100000,
    "lacs": 100000,
    "लाख": 100000,
    "k": 1000,
    "thousand": 1000,
    "हजार": 1000,
    "हज़ार": 1000,
    "crore": 10000000,
    "करोड़": 10000000,
}


def contains(text: str, term: str) -> bool:
    return re.search(r"(?<!\S)" + re.escape(term) + r"(?!\S)", text) is not None


def extract(text: str) -> Profile:
    raw = normalize(text)
    text = re.sub(r"[,!?;()]", " ", raw).lower()
    words = re.sub(r"[.:]", " ", text)
    words = " ".join(words.split())
    profile = {}
    for state, hindi in STATES.items():
        if contains(words, state.lower()) or contains(words, hindi):
            profile["state"] = state
            break
    if "state" not in profile:
        for alias, state in ALIASES.items():
            if re.search(
                r"(?:from|in|का|की|से)\s+" + re.escape(alias) + r"(?:\s|$)", text
            ) or (alias in {"यूपी", "नई दिल्ली"} and contains(words, alias)):
                profile["state"] = state
                break
    for occupation, tokens in OCCUPATIONS.items():
        if any(contains(words, token) for token in tokens):
            profile["occupation"] = occupation
            break
    category = re.search(
        r"\b(sc|st|obc|ews)\b|अनुसूचित जाति|अनुसूचित जनजाति|सामान्य वर्ग", words
    )
    if category:
        value = category[0]
        profile["category"] = {
            "अनुसूचित जाति": "SC",
            "अनुसूचित जनजाति": "ST",
            "सामान्य वर्ग": "General",
        }.get(value, value.upper())
    if any(
        contains(words, token)
        for token in (
            "woman",
            "girl",
            "female",
            "महिला",
            "लड़की",
            "छात्रा",
            "विधवा",
            "widow",
        )
    ):
        profile["gender"] = "woman"
    elif any(contains(words, token) for token in ("man", "boy", "male", "पुरुष", "लड़का")):
        profile["gender"] = "man"
    if (
        contains(words, "widow")
        or contains(words, "विधवा")
        or contains(words, "widowed")
    ):
        profile["marital_status"] = "widowed"
    age = re.search(
        r"(\d{1,3})\s*(?:-\s*)?(?:years?[- ]old|year-old|वर्ष|साल)|(?:age|उम्र|आयु)\s*[:=]?\s*(\d{1,3})",
        text,
    )
    if age and int(age[1] or age[2]) <= 125:
        profile["age"] = int(age[1] or age[2])
    grouped = re.sub(r"(\d),(?=\d)", r"\1", raw).lower()
    income = INCOME.search(grouped) or HINDI_INCOME.search(grouped)
    if income and not re.search(r"(?:per month|monthly|मासिक|प्रति माह)", grouped):
        amount = round(float(income[1]) * MULTIPLIERS.get(income[2], 1))
        if amount <= 100_000_000:
            profile["income_annual"] = amount
    mark = re.search(r"(?<!\d)(\d{1,3}(?:\.\d+)?)\s*(?:%|percent\b|प्रतिशत)", text)
    if mark and float(mark[1]) <= 100:
        profile["percentage"] = float(mark[1])
    if re.search(r"\bb\.?\s*tech\b|बी\.?\s*टेक", text):
        profile.update(
            course="B.Tech", education_level="undergraduate", occupation="student"
        )
    children = re.search(
        r"\b(\d{1,2}|two|one)\s+(?:children|child)|(?<!\S)(\d{1,2}|दो|एक)\s+बच्च", text
    )
    if children:
        count = children[1] or children[2]
        number = {"two": 2, "one": 1, "दो": 2, "एक": 1}.get(
            count, int(count) if count.isdecimal() else 0
        )
        if number <= 30:
            profile["children"] = number
    return Profile.model_validate(profile)
