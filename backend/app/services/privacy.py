import re
import unicodedata

PAN = re.compile(r"(?i)\b[a-z]{5}\s*\d{4}\s*[a-z]\b")
LONG_NUMBER = re.compile(r"(?<!\d)(?:\d[ .-]?){8,}\d(?!\d)")
SECRET_CONTEXT = re.compile(
    r"(?i)(?:aadha?a?r|pan|otp|passport|voter\s*id|account\s*(?:no\.?|number)|"
    r"आधार|ओटीपी|खाता\s*(?:संख्या|नंबर))\s*(?:number|no\.?|is|है|[:#=-])*\s*[a-z0-9-]*\d[a-z0-9-]*"
)


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    return "".join(
        str(unicodedata.decimal(char)) if char.isdecimal() else char
        for char in text
        if unicodedata.category(char) != "Cf"
    )


def sensitive(text: str) -> bool:
    text = normalize(text)
    return any(pattern.search(text) for pattern in (PAN, LONG_NUMBER, SECRET_CONTEXT))
