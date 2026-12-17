from datetime import datetime, timedelta, timezone
from typing import Annotated
from uuid import uuid4

import bcrypt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import JWT_SECRET
from app.models import Account, SessionToken, database
from app.schemas import StrictModel

router = APIRouter(prefix="/auth", tags=["auth"])
bearer = HTTPBearer(auto_error=False)
DB = Annotated[Session, Depends(database)]
ACCESS_MINUTES = 15
REFRESH_DAYS = 14
DUMMY_HASH = bcrypt.hashpw(b"invalid account password", bcrypt.gensalt())


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str = Field(
        min_length=5, max_length=254, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$"
    )
    password: str = Field(min_length=10, max_length=72)

    @field_validator("password")
    @classmethod
    def validate_password_bytes(cls, value: str) -> str:
        if len(value.encode()) > 72:
            raise ValueError("Passwords must fit within 72 UTF-8 bytes.")
        return value


class RefreshRequest(StrictModel):
    refresh_token: str = Field(min_length=32, max_length=4096)


def unauthorized():
    return HTTPException(
        401, "Authentication required.", headers={"WWW-Authenticate": "Bearer"}
    )


def read_token(token: str, kind: str) -> dict:
    try:
        claims = jwt.decode(
            token, JWT_SECRET, algorithms=["HS256"], issuer="schemesathi"
        )
    except JWTError as exc:
        raise unauthorized() from exc
    if claims.get("kind") != kind or not all(
        key in claims for key in ("sub", "sid", "jti", "exp")
    ):
        raise unauthorized()
    return claims


def sign(
    account: Account, session: SessionToken, kind: str, exp: datetime, token_id: str
) -> str:
    return jwt.encode(
        {
            "sub": account.id,
            "sid": session.id,
            "kind": kind,
            "exp": exp,
            "iss": "schemesathi",
            "jti": token_id,
        },
        JWT_SECRET,
        algorithm="HS256",
    )


def token_pair(account: Account, session: SessionToken) -> dict:
    return {
        "access_token": sign(
            account,
            session,
            "access",
            datetime.now(timezone.utc) + timedelta(minutes=ACCESS_MINUTES),
            str(uuid4()),
        ),
        "refresh_token": sign(
            account, session, "refresh", session.expires_at, session.refresh_id
        ),
        "token_type": "bearer",
        "user": {"email": account.email, "role": account.role},
    }


def current_session(
    db: DB,
    authorization: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> tuple[Account, SessionToken]:
    if authorization is None:
        raise unauthorized()
    claims = read_token(authorization.credentials, "access")
    session = db.get(SessionToken, claims["sid"])
    if session is None or session.account_id != claims["sub"]:
        raise unauthorized()
    account = db.get(Account, session.account_id)
    if account is None:
        raise unauthorized()
    return account, session


def current_user(
    session: Annotated[tuple[Account, SessionToken], Depends(current_session)],
) -> Account:
    return session[0]


def admin_only(account: Annotated[Account, Depends(current_user)]) -> Account:
    if account.role != "admin":
        raise HTTPException(403, "Administrator access is required.")
    return account


User = Annotated[Account, Depends(current_user)]
Admin = Annotated[Account, Depends(admin_only)]


def start_session(account: Account, db: Session) -> dict:
    session = SessionToken(
        id=str(uuid4()),
        account_id=account.id,
        refresh_id=str(uuid4()),
        expires_at=datetime.now(timezone.utc) + timedelta(days=REFRESH_DAYS),
    )
    db.add(session)
    db.commit()
    return token_pair(account, session)


@router.post("/register", status_code=201)
def register(body: Credentials, db: DB):
    account = Account(
        id=str(uuid4()),
        email=body.email.lower(),
        password_hash=bcrypt.hashpw(body.password.encode(), bcrypt.gensalt()).decode(
            "ascii"
        ),
    )
    db.add(account)
    try:
        db.flush()
    except IntegrityError as exc:
        raise HTTPException(409, "This email is already registered.") from exc
    return start_session(account, db)


@router.post("/login")
def login(body: Credentials, db: DB):
    account = db.scalar(select(Account).where(Account.email == body.email.lower()))
    hashed = account.password_hash.encode("ascii") if account else DUMMY_HASH
    if not bcrypt.checkpw(body.password.encode(), hashed) or account is None:
        raise unauthorized()
    return start_session(account, db)


@router.post("/refresh")
def refresh(body: RefreshRequest, db: DB):
    claims = read_token(body.refresh_token, "refresh")
    new_id = str(uuid4())
    updated = db.execute(
        update(SessionToken)
        .where(
            SessionToken.id == claims["sid"],
            SessionToken.account_id == claims["sub"],
            SessionToken.refresh_id == claims["jti"],
        )
        .values(refresh_id=new_id)
    )
    if updated.rowcount != 1:
        raise unauthorized()
    session = db.get(SessionToken, claims["sid"])
    account = db.get(Account, claims["sub"])
    if session is None or account is None:
        raise unauthorized()
    db.commit()
    return token_pair(account, session)


@router.get("/me")
def me(account: User):
    return {"email": account.email, "role": account.role}


@router.post("/logout", status_code=204)
def logout(
    db: DB, session: Annotated[tuple[Account, SessionToken], Depends(current_session)]
):
    db.delete(session[1])
    db.commit()
