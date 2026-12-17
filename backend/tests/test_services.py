from datetime import date

import pytest
from pydantic import ValidationError

from app.schemas import Criterion, Group, Profile, Scheme, Text
from app.services.assistant import respond
from app.services.catalog import catalog
from app.services.deadlines import deadline_status, reminders
from app.services.ics_export import export_calendar
from app.services.privacy import sensitive
from app.services.profile_extractor import extract
from app.services.rule_engine import evaluate
from app.services.search import search


@pytest.mark.parametrize(
    ("text", "key", "expected"),
    [
        ("I am 21 years old", "age", 21),
        ("age: 19", "age", 19),
        ("उम्र ४३ साल", "age", 43),
        ("मैं 70 वर्ष की हूँ", "age", 70),
        ("from Bihar", "state", "Bihar"),
        ("from UP", "state", "Uttar Pradesh"),
        ("I study in Delhi", "state", "Delhi"),
        ("मैं महाराष्ट्र से हूँ", "state", "Maharashtra"),
        ("मैं बिहार से हूँ", "state", "Bihar"),
        ("छात्रा राजस्थान से", "state", "Rajasthan"),
        ("SC student", "category", "SC"),
        ("OBC worker", "category", "OBC"),
        ("ST student", "category", "ST"),
        ("मैं अनुसूचित जाति से हूँ", "category", "SC"),
        ("अनुसूचित जनजाति का छात्र", "category", "ST"),
        ("सामान्य वर्ग", "category", "General"),
        ("family income 2 lakh", "income_annual", 200000),
        ("income ₹2,50,000", "income_annual", 250000),
        ("income 2.5 lacs", "income_annual", 250000),
        ("आय २ लाख है", "income_annual", 200000),
        ("75 हजार की आय", "income_annual", 75000),
        ("income 40k", "income_annual", 40000),
        ("I am a farmer", "occupation", "farmer"),
        ("मैं किसान हूँ", "occupation", "farmer"),
        ("I am a student", "occupation", "student"),
        ("मैं छात्रा हूँ", "gender", "woman"),
        ("I am a widow", "marital_status", "widowed"),
        ("मैं विधवा हूँ", "marital_status", "widowed"),
        ("I study B.Tech", "course", "B.Tech"),
        ("मैं बी.टेक में हूँ", "course", "B.Tech"),
        ("I scored 81.5%", "percentage", 81.5),
        ("अंक ८५ प्रतिशत", "percentage", 85),
        ("I have two children", "children", 2),
        ("मेरे दो बच्चे हैं", "children", 2),
        ("monthly income 20000", "income_annual", None),
        ("hi", "age", None),
    ],
)
def test_bilingual_extraction(text, key, expected):
    assert getattr(extract(text), key) == expected


def test_income_and_percentile_boundaries():
    rules = catalog()["pm-usp-csss"].rules
    answers = {
        "income_annual": 450000,
        "board_percentile": 80.01,
        "regular_course": True,
        "has_other_scholarship": False,
        "meets_csss_application_rules": True,
    }
    assert evaluate(rules, Profile(**answers))["status"] == "eligible"
    assert (
        evaluate(rules, Profile(**{**answers, "income_annual": 450001}))["status"]
        == "not-eligible"
    )
    assert (
        evaluate(rules, Profile(**{**answers, "board_percentile": 80}))["status"]
        == "not-eligible"
    )


def test_recursion_and_unknown_values():
    label = Text(en="Test requirement", hi="परीक्षण शर्त")
    alternative = Group(
        operator="or",
        rules=[
            Criterion(field="category", op="in", value=["SC", "ST"], label=label),
            Criterion(field="bpl", op="eq", value=True, label=label),
        ],
    )
    outer = Group(
        operator="and",
        rules=[
            Criterion(field="age", op="between", value=[18, 40], label=label),
            alternative,
        ],
    )
    assert evaluate(outer, Profile(age=18, category="SC"))["status"] == "eligible"
    assert evaluate(outer, Profile(age=40, bpl=True))["score"] == 100
    assert (
        evaluate(outer, Profile(age=30, category="General"))["status"]
        == "likely-eligible"
    )
    assert (
        evaluate(outer, Profile(age=30, category="General", bpl=False))["status"]
        == "not-eligible"
    )
    assert evaluate(outer, Profile())["status"] == "need-more-info"


def test_bad_rules_and_official_urls_are_rejected():
    with pytest.raises(ValidationError):
        Criterion(field="state", op="lte", value=5, label=Text(en="Bad", hi="गलत"))
    raw = catalog()["pm-kisan"].model_dump()
    for url in [
        "https://pmkisan.gov.in.example.com",
        "https://user@pmkisan.gov.in",
        "http://pmkisan.gov.in",
    ]:
        with pytest.raises(ValidationError):
            Scheme.model_validate({**raw, "official_url": url})
    assert len(catalog()) >= 11


def test_search_ranks_exact_terms_and_supports_hindi():
    schemes = list(catalog().values())
    assert search("PM Kisan", schemes)[0].id == "pm-kisan"
    assert search("उज्ज्वला", schemes)[0].id == "ujjwala"
    assert search("martian orbital spacecraft", schemes) == []


def test_unknown_assistant_and_official_sources():
    schemes = list(catalog().values())
    assert (
        respond("When did Neptune discover its moons?", "en", schemes)["sources"] == []
    )
    assert respond("खेत पर मंगल ग्रह की उम्र क्या है", "hi", schemes)["sources"] == []
    result = respond(
        "What documents are required?", "en", schemes, catalog()["ujjwala"]
    )
    assert "deprivation declaration" in result["answer"].lower()
    assert result["sources"][0]["url"].endswith("pmuy.gov.in/ujjwala2.html")


def test_deadlines_calendar_and_reminders():
    scheme = catalog()["pm-usp-csss"]
    assert deadline_status(scheme, date(2026, 12, 16)) == "open"
    assert deadline_status(scheme, date(2026, 12, 24)) == "closing-soon"
    assert deadline_status(scheme, date(2026, 12, 31)) == "closing-soon"
    assert deadline_status(scheme, date(2027, 1, 1)) == "closed"
    assert [row["days"] for row in reminders([scheme], date(2026, 12, 28))] == [3]
    assert "DTSTART;VALUE=DATE:20261231\r\n" in export_calendar([scheme])


@pytest.mark.parametrize(
    "value",
    [
        "1234 5678 9012",
        "ABCDE1234Z",
        "आधार १२३४-५६७८-९०१२",
        "OTP 7788",
        "account number 12345678",
    ],
)
def test_sensitive_data_detection(value):
    assert sensitive(value)


def test_search_amount_is_not_treated_as_a_secret():
    assert not sensitive("family annual income ₹2,50,000")


def test_source_confirmation_is_specific_to_each_scheme():
    scheme = catalog()["aicte-pragati-degree"]
    common = dict(occupation="student", gender="woman", income_annual=800_000)
    assert evaluate(scheme.rules, Profile(**common))["status"] == "likely-eligible"
    irrelevant = Profile(**common, source_checks={"aicte-pragati-diploma": True})
    assert evaluate(scheme.rules, irrelevant)["status"] == "likely-eligible"
    eligible = Profile(**common, source_checks={scheme.id: True})
    assert evaluate(scheme.rules, eligible)["status"] == "eligible"
    denied = Profile(**common, source_checks={scheme.id: False})
    assert evaluate(scheme.rules, denied)["status"] == "not-eligible"
    over_limit = Profile(
        **{**common, "income_annual": 800_001}, source_checks={scheme.id: True}
    )
    assert evaluate(scheme.rules, over_limit)["status"] == "not-eligible"


def test_release_catalog_coverage_and_active_cycle_data():
    schemes = catalog()
    assert len(schemes) >= 80
    assert {"Uttar Pradesh", "Bihar", "Maharashtra", "Rajasthan", "Delhi"} <= {
        row.state for row in schemes.values()
    }
    assert set(
        [
            "disability",
            "education",
            "health",
            "housing",
            "farmer",
            "employment",
            "business",
            "pension",
            "women",
            "scholarship",
            "senior",
        ]
    ) <= {category for row in schemes.values() for category in row.categories}
    assert all(
        row.documents and row.steps and row.rules.rules for row in schemes.values()
    )
    assert (
        deadline_status(schemes["aicte-pragati-degree"], date(2026, 12, 17)) == "open"
    )
    assert (
        deadline_status(schemes["yasasvi-top-college"], date(2026, 12, 17)) == "closed"
    )
    assert (
        deadline_status(schemes["national-means-cum-merit"], date(2026, 12, 17))
        == "verify-at-source"
    )


def test_assistant_quotes_the_confirmed_window_and_finds_the_right_state():
    schemes = list(catalog().values())
    row = catalog()["aicte-pragati-degree"]
    assert (
        "2026-12-31" in respond("When is the deadline?", "en", schemes, row)["answer"]
    )
    response = respond("Find scholarship in Bihar", "en", schemes)
    assert response["sources"]
    assert all(
        catalog()[item["id"]].state in {None, "Bihar"} for item in response["sources"]
    )
