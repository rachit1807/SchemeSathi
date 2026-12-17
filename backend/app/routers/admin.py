import csv
import io
import json

from fastapi import APIRouter, HTTPException, Query, Response
from pydantic import Field, ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import StaleDataError

from app.models import CatalogEntry, CatalogMetric, CatalogVersion, Feedback
from app.routers.auth import Admin, DB
from app.routers.schemes import check_sensitive, public_catalog
from app.schemas import Scheme, StrictModel
from app.services.catalog import catalog, load_json
from app.services.deadlines import india_today

router = APIRouter(prefix="/admin", tags=["administration"])


def validate_content(scheme):
    categories = load_json("categories")
    states = load_json("states")
    if (
        not set(scheme.categories) <= categories.keys()
        or scheme.state
        and scheme.state not in states
    ):
        raise HTTPException(422, "Choose known categories and a recognized state.")
    if scheme.last_verified > india_today():
        raise HTTPException(422, "The verification date cannot be in the future.")
    for field in ["name", "department", "summary", "benefits", "source_note"]:
        text = getattr(scheme, field)
        check_sensitive(text.en)
        check_sensitive(text.hi)


def save_entry(scheme, archived, db):
    row = db.get(CatalogEntry, scheme.id)
    content = scheme.model_dump(mode="json")
    if row is None:
        row = CatalogEntry(id=scheme.id, content=content, archived=archived)
        db.add(row)
    elif row.content == content and row.archived == archived:
        return row
    else:
        row.content = content
        row.archived = archived
    try:
        db.flush()
    except (IntegrityError, StaleDataError) as exc:
        raise HTTPException(409, "This entry changed. Reload and retry.") from exc
    db.add(
        CatalogVersion(
            scheme_id=scheme.id,
            revision=row.revision,
            content=content,
            archived=archived,
        )
    )
    return row


@router.get("/schemes")
def admin_schemes(_: Admin, db: DB):
    rows = {
        key: {"id": key, "content": value, "archived": False, "revision": 0}
        for key, value in catalog().items()
    }
    for item in db.scalars(select(CatalogEntry)):
        rows[item.id] = {
            "id": item.id,
            "content": item.content,
            "archived": item.archived,
            "revision": item.revision,
        }
    return list(rows.values())


@router.put("/schemes/{scheme_id}")
def upsert(scheme_id: str, scheme: Scheme, _: Admin, db: DB):
    if scheme_id != scheme.id:
        raise HTTPException(422, "The path and scheme IDs must match.")
    validate_content(scheme)
    row = save_entry(scheme, False, db)
    db.commit()
    return {"id": row.id, "revision": row.revision}


@router.post("/schemes/{scheme_id}/archive")
def archive(scheme_id: str, _: Admin, db: DB):
    row = db.get(CatalogEntry, scheme_id)
    scheme = Scheme.model_validate(row.content) if row else catalog().get(scheme_id)
    if scheme is None:
        raise HTTPException(404, "Scheme not found.")
    row = save_entry(scheme, True, db)
    db.commit()
    return {"archived": True, "revision": row.revision}


@router.get("/schemes/{scheme_id}/versions")
def versions(scheme_id: str, _: Admin, db: DB):
    rows = db.scalars(
        select(CatalogVersion)
        .where(CatalogVersion.scheme_id == scheme_id)
        .order_by(CatalogVersion.revision.desc())
    )
    result = [
        {
            "revision": row.revision,
            "content": row.content,
            "archived": row.archived,
            "created_at": row.created_at,
        }
        for row in rows
    ]
    seed = catalog().get(scheme_id)
    if seed:
        result.append(
            {"revision": 0, "content": seed, "archived": False, "created_at": None}
        )
    if not result:
        raise HTTPException(404, "Scheme not found.")
    return result


@router.get("/stale")
def stale(_: Admin, db: DB):
    today = india_today()
    return [
        scheme
        for scheme in public_catalog(db).values()
        if (today - scheme.last_verified).days > 90
    ]


@router.get("/reports")
def reports(_: Admin, db: DB):
    return [
        {
            "id": row.id,
            "scheme_id": row.scheme_id,
            "message": row.message,
            "created_at": row.created_at,
            "reviewed": row.reviewed,
        }
        for row in db.scalars(
            select(Feedback)
            .where(Feedback.kind == "report")
            .order_by(Feedback.created_at.desc())
        )
    ]


@router.post("/reports/{report_id}/review")
def review(report_id: str, _: Admin, db: DB):
    row = db.get(Feedback, report_id)
    if row is None or row.kind != "report":
        raise HTTPException(404, "Report not found.")
    row.reviewed = True
    db.commit()
    return {"reviewed": True}


@router.get("/export")
def export_data(_: Admin, db: DB, format: str = Query("json", pattern="^(json|csv)$")):
    schemes = list(public_catalog(db).values())
    if format == "json":
        return schemes
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["id", "scheme_json"])
    for scheme in schemes:
        writer.writerow([scheme.id, scheme.model_dump_json()])
    return Response(buffer.getvalue(), media_type="text/csv")


@router.post("/import")
def import_data(schemes: list[Scheme], _: Admin, db: DB):
    if len(schemes) > 500 or len({row.id for row in schemes}) != len(schemes):
        raise HTTPException(422, "Import up to 500 unique schemes per batch.")
    for scheme in schemes:
        validate_content(scheme)
        save_entry(scheme, False, db)
    db.commit()
    return {"imported": len(schemes)}


class CsvImport(StrictModel):
    csv_text: str = Field(min_length=1, max_length=3_000_000)


@router.post("/import/csv")
def import_csv(body: CsvImport, admin: Admin, db: DB):
    try:
        reader = csv.DictReader(io.StringIO(body.csv_text))
        if reader.fieldnames != ["id", "scheme_json"]:
            raise ValueError("Invalid columns")
        schemes = []
        for row in reader:
            if len(schemes) >= 500:
                raise ValueError("Too many rows")
            scheme = Scheme.model_validate_json(row["scheme_json"])
            if row["id"] != scheme.id:
                raise ValueError("ID mismatch")
            schemes.append(scheme)
    except (csv.Error, TypeError, ValueError, ValidationError) as exc:
        raise HTTPException(
            422, "Use the exported id,scheme_json CSV layout and valid scheme entries."
        ) from exc
    return import_data(schemes, admin, db)


@router.get("/analytics")
def analytics(_: Admin, db: DB):
    totals = {"search": {}, "profile_type": {}, "match": {}}
    for row in db.scalars(
        select(CatalogMetric).order_by(CatalogMetric.count.desc(), CatalogMetric.key)
    ):
        totals[row.kind][row.key] = row.count
    requests = totals["match"].get("requests", 0)
    matches = totals["match"].get("with_potential_match", 0)
    return {
        "top_schemes": [
            {"id": key, "count": value}
            for key, value in list(totals["search"].items())[:10]
        ],
        "profile_types": [
            {"name": key, "count": value}
            for key, value in totals["profile_type"].items()
        ],
        "evaluations": requests,
        "evaluations_with_matches": matches,
        "match_rate": round(matches / requests * 100, 1) if requests else None,
    }
