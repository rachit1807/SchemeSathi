from typing import Literal

from fastapi import APIRouter, HTTPException, Query
from pydantic import Field
from sqlalchemy import func, select

from app.models import CatalogEntry, CatalogMetric, Feedback
from app.routers.auth import DB
from app.schemas import Profile, Scheme, StrictModel
from app.services.assistant import respond
from app.services.catalog import catalog, load_json
from app.services.deadlines import deadline_status, india_today
from app.services.metrics import bump
from app.services.privacy import sensitive
from app.services.profile_extractor import extract
from app.services.rule_engine import evaluate
from app.services.search import search

router = APIRouter(tags=["catalog"])


def public_catalog(db: DB) -> dict[str, Scheme]:
    result = catalog().copy()
    for record in db.scalars(select(CatalogEntry)):
        if record.archived:
            result.pop(record.id, None)
        else:
            result[record.id] = Scheme.model_validate(record.content)
    return result


def find_scheme(scheme_id: str, db: DB) -> Scheme:
    record = db.get(CatalogEntry, scheme_id)
    scheme = (
        None
        if record and record.archived
        else (
            Scheme.model_validate(record.content)
            if record
            else catalog().get(scheme_id)
        )
    )
    if scheme is None:
        raise HTTPException(404, "Scheme not found.")
    return scheme


def check_sensitive(value: str) -> None:
    if sensitive(value):
        raise HTTPException(
            422, "Remove identification, account, and verification numbers."
        )


def check_profile(profile: Profile) -> None:
    for value in profile.model_dump(exclude_none=True).values():
        if isinstance(value, str):
            check_sensitive(value)
    if profile.state and profile.state not in load_json("states"):
        raise HTTPException(422, "Choose a recognized state or union territory.")


def scheme_item(scheme: Scheme) -> dict:
    return {**scheme.model_dump(), "window": deadline_status(scheme, india_today())}


class TextQuery(StrictModel):
    text: str = Field(min_length=1, max_length=500)


class ChatQuery(TextQuery):
    language: Literal["en", "hi"] = "en"
    scheme_id: str | None = Field(default=None, max_length=100)


class MatchQuery(StrictModel):
    record_metrics: bool = False
    profile: Profile = Field(default_factory=Profile)
    scheme_id: str | None = Field(default=None, max_length=100)


@router.get("/metadata")
def metadata():
    return {"categories": load_json("categories"), "states": load_json("states")}


@router.get("/schemes")
def list_schemes(
    db: DB,
    q: str = Query("", max_length=160),
    category: str | None = None,
    state: str | None = None,
    level: Literal["central", "state"] | None = None,
    window: str | None = None,
    benefit_type: str | None = None,
):
    check_sensitive(q)
    today = india_today()
    schemes = [
        scheme
        for scheme in public_catalog(db).values()
        if (not category or category in scheme.categories)
        and (not state or not scheme.state or state == scheme.state)
        and (not level or scheme.level == level)
        and (not window or deadline_status(scheme, today) == window)
        and (not benefit_type or scheme.benefit_type == benefit_type)
    ]
    results = search(q, schemes)
    if q.strip() and results:
        bump(db, [("search", results[0].id, 1)])
    return [scheme_item(scheme) for scheme in results]


@router.post("/search")
def search_catalog(body: TextQuery, db: DB):
    check_sensitive(body.text)
    matches = search(body.text, list(public_catalog(db).values()))
    if matches:
        bump(db, [("search", matches[0].id, 1)])
    return [scheme_item(row) for row in matches]


@router.get("/discover")
def discover(db: DB):
    schemes = public_catalog(db)
    trending = db.scalars(
        select(CatalogMetric.key)
        .where(CatalogMetric.kind == "search")
        .order_by(CatalogMetric.count.desc(), CatalogMetric.key)
        .limit(12)
    )
    return {
        "trending": [key for key in trending if key in schemes][:6],
        "recent": [
            row.id
            for row in sorted(
                schemes.values(),
                key=lambda item: item.last_verified,
                reverse=True,
            )[:6]
        ],
    }


@router.get("/schemes/compare")
def compare(db: DB, ids: list[str] = Query(min_length=2, max_length=3)):
    if len(set(ids)) != len(ids):
        raise HTTPException(422, "Choose distinct schemes.")
    return [scheme_item(find_scheme(scheme_id, db)) for scheme_id in ids]


@router.get("/schemes/{scheme_id}")
def detail(scheme_id: str, db: DB):
    scheme = find_scheme(scheme_id, db)
    others = [
        other
        for other in public_catalog(db).values()
        if other.id != scheme.id and set(scheme.categories) & set(other.categories)
    ]
    reported = db.scalar(
        select(func.count(func.distinct(Feedback.account_id))).where(
            Feedback.scheme_id == scheme.id,
            Feedback.kind == "applied",
        )
    )
    return {
        **scheme_item(scheme),
        "similar": [scheme_item(row) for row in others[:3]],
        "reported_applications": reported,
    }


@router.post("/extract")
def extract_profile(body: TextQuery):
    check_sensitive(body.text)
    return extract(body.text).model_dump(exclude_none=True)


@router.post("/recommendations")
def recommendations(body: MatchQuery, db: DB):
    check_profile(body.profile)
    schemes = (
        [find_scheme(body.scheme_id, db)]
        if body.scheme_id
        else list(public_catalog(db).values())
    )
    results = [
        {"scheme_id": scheme.id, **evaluate(scheme.rules, body.profile)}
        for scheme in schemes
    ]
    if (
        body.record_metrics
        and body.scheme_id is None
        and body.profile.model_dump(exclude_none=True)
    ):
        metrics = [("match", "requests", 1)]
        if body.profile.occupation:
            metrics.append(("profile_type", body.profile.occupation, 1))
        if any(
            result["status"] in {"eligible", "likely-eligible"} for result in results
        ):
            metrics.append(("match", "with_potential_match", 1))
        bump(db, metrics)
    order = {
        "eligible": 0,
        "likely-eligible": 1,
        "need-more-info": 2,
        "not-eligible": 3,
    }
    return sorted(
        results,
        key=lambda item: (order[item["status"]], -item["score"], item["scheme_id"]),
    )


@router.post("/assistant")
def assistant(body: ChatQuery, db: DB):
    check_sensitive(body.text)
    selected = find_scheme(body.scheme_id, db) if body.scheme_id else None
    return respond(
        body.text, body.language, list(public_catalog(db).values()), selected
    )
