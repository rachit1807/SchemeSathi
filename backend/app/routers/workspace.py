from datetime import date
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Response
from pydantic import Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import StaleDataError

from app.models import Activity, Feedback, SavedProfile, now
from app.routers.auth import DB, User
from app.routers.schemes import (
    check_profile,
    check_sensitive,
    find_scheme,
    public_catalog,
)
from app.schemas import Profile, StrictModel
from app.services.deadlines import deadline_status, india_today, reminders
from app.services.ics_export import export_calendar

router = APIRouter(tags=["workspace"])

Stage = Literal["interested", "collecting", "applied", "review", "approved", "rejected"]


class ProfileInput(StrictModel):
    label: str = Field(min_length=1, max_length=70)
    answers: Profile


class ActivityInput(StrictModel):
    saved: bool | None = None
    documents: list[str] | None = Field(default=None, max_length=60)
    status: Stage | None = None
    note: str | None = Field(default=None, max_length=500)
    applied_date: date | None = None
    reference: str | None = Field(default=None, max_length=100)


class FeedbackInput(StrictModel):
    kind: Literal["correct", "report", "applied"]
    message: str = Field(default="", max_length=500)


def profile_output(row):
    return {"id": row.id, "label": row.label, "answers": row.answers}


def activity_output(row):
    return {
        "scheme_id": row.scheme_id,
        "saved": row.saved,
        "documents": row.documents,
        "status": row.status,
        "note": row.note,
        "reference": row.reference,
        "applied_date": row.applied_date,
        "history": row.history,
        "revision": row.revision,
    }


def user_profiles(account, db):
    return db.scalars(select(SavedProfile).where(SavedProfile.account_id == account.id))


def user_activity(account, db):
    return db.scalars(select(Activity).where(Activity.account_id == account.id))


@router.get("/profiles")
def profiles(account: User, db: DB):
    return [profile_output(row) for row in user_profiles(account, db)]


@router.post("/profiles", status_code=201)
def add_profile(body: ProfileInput, account: User, db: DB):
    check_sensitive(body.label)
    check_profile(body.answers)
    row = SavedProfile(
        id=str(uuid4()),
        account_id=account.id,
        label=body.label,
        answers=body.answers.model_dump(exclude_none=True),
    )
    db.add(row)
    db.commit()
    return profile_output(row)


def owned_profile(profile_id, account, db):
    row = db.get(SavedProfile, profile_id)
    if row is None or row.account_id != account.id:
        raise HTTPException(404, "Profile not found.")
    return row


@router.put("/profiles/{profile_id}")
def replace_profile(profile_id: str, body: ProfileInput, account: User, db: DB):
    check_sensitive(body.label)
    check_profile(body.answers)
    row = owned_profile(profile_id, account, db)
    row.label = body.label
    row.answers = body.answers.model_dump(exclude_none=True)
    db.commit()
    return profile_output(row)


@router.delete("/profiles/{profile_id}", status_code=204)
def remove_profile(profile_id: str, account: User, db: DB):
    db.delete(owned_profile(profile_id, account, db))
    db.commit()


@router.get("/activity")
def activities(account: User, db: DB):
    return [activity_output(row) for row in user_activity(account, db)]


@router.patch("/activity/{scheme_id}")
def patch_activity(scheme_id: str, body: ActivityInput, account: User, db: DB):
    scheme = find_scheme(scheme_id, db)
    patch = body.model_dump(exclude_unset=True, mode="json")
    if body.note is not None:
        check_sensitive(body.note)
    if body.reference is not None:
        check_sensitive(body.reference)
    if body.documents is not None and set(body.documents) - {
        doc.id for doc in scheme.documents
    }:
        raise HTTPException(422, "Unknown document for this scheme.")
    row = db.get(Activity, (account.id, scheme_id))
    if row is None:
        row = Activity(
            account_id=account.id,
            scheme_id=scheme_id,
            history=[],
            documents=[],
            saved=False,
            note="",
        )
        db.add(row)
    if "status" in patch and row.status != body.status:
        row.history = [*row.history, {"status": body.status, "at": now().isoformat()}]
    for key, value in patch.items():
        if key in {"saved", "documents", "note"} and value is None:
            raise HTTPException(422, f"{key} cannot be null.")
        setattr(row, key, value)
    try:
        db.commit()
    except (IntegrityError, StaleDataError) as exc:
        raise HTTPException(409, "This item changed. Reload it and try again.") from exc
    return activity_output(row)


def saved_schemes(account, db):
    schemes = public_catalog(db)
    return [
        schemes[row.scheme_id]
        for row in user_activity(account, db)
        if row.saved and row.scheme_id in schemes
    ]


@router.get("/reminders")
def reminder_list(account: User, db: DB):
    today = india_today()
    schemes = saved_schemes(account, db)
    upcoming = [
        {"id": scheme.id, "name": scheme.name, "deadline": scheme.deadline}
        for scheme in schemes
        if isinstance(scheme.deadline, date)
        and deadline_status(scheme, today) in {"open", "closing-soon"}
    ]
    return {
        "reminders": reminders(schemes, today),
        "upcoming": sorted(upcoming, key=lambda item: item["deadline"]),
    }


@router.get("/calendar.ics")
def calendar(account: User, db: DB):
    today = india_today()
    active = [
        row
        for row in saved_schemes(account, db)
        if deadline_status(row, today) in {"open", "closing-soon"}
    ]
    return Response(
        export_calendar(active),
        media_type="text/calendar",
        headers={"Content-Disposition": "attachment; filename=schemesathi.ics"},
    )


@router.post("/schemes/{scheme_id}/feedback", status_code=201)
def send_feedback(scheme_id: str, body: FeedbackInput, account: User, db: DB):
    find_scheme(scheme_id, db)
    check_sensitive(body.message)
    if body.kind == "report" and not body.message:
        raise HTTPException(422, "Describe the outdated information.")
    if body.kind != "report":
        previous = db.scalar(
            select(Feedback.id)
            .where(
                Feedback.account_id == account.id,
                Feedback.scheme_id == scheme_id,
                Feedback.kind == body.kind,
            )
            .limit(1)
        )
        if previous:
            return {"received": True}
    db.add(
        Feedback(
            id=str(uuid4()),
            account_id=account.id,
            scheme_id=scheme_id,
            kind=body.kind,
            message=body.message,
        )
    )
    db.commit()
    return {"received": True}


@router.get("/account/export")
def export_account(account: User, db: DB):
    feedback = db.scalars(select(Feedback).where(Feedback.account_id == account.id))
    return {
        "email": account.email,
        "profiles": [profile_output(row) for row in user_profiles(account, db)],
        "activities": [activity_output(row) for row in user_activity(account, db)],
        "feedback": [
            {
                "scheme_id": row.scheme_id,
                "kind": row.kind,
                "message": row.message,
                "created_at": row.created_at,
            }
            for row in feedback
        ],
    }


@router.delete("/account", status_code=204)
def delete_account(account: User, db: DB):
    db.delete(account)
    db.commit()
