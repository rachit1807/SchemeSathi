from __future__ import annotations

from datetime import date
from typing import Annotated, Literal, Self, get_args, get_origin
from urllib.parse import urlsplit

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    field_validator,
    model_validator,
)


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Text(StrictModel):
    en: str = Field(min_length=1)
    hi: str = Field(min_length=1)


SourceCheckKey = Annotated[
    str, Field(min_length=3, max_length=100, pattern=r"^[a-z][a-z0-9-]+$")
]


class Profile(StrictModel):
    source_checks: dict[SourceCheckKey, StrictBool] | None = Field(
        default=None, max_length=150
    )
    age: int | None = Field(default=None, ge=0, le=125)
    gender: Literal["woman", "man", "nonbinary", "other"] | None = None
    state: str | None = Field(default=None, max_length=48)
    district: str | None = Field(default=None, max_length=70)
    category: Literal["General", "OBC", "SC", "ST", "EWS"] | None = None
    minority: bool | None = None
    income_annual: int | None = Field(default=None, ge=0, le=100_000_000)
    occupation: (
        Literal[
            "student",
            "farmer",
            "worker",
            "self-employed",
            "entrepreneur",
            "unemployed",
            "homemaker",
            "senior citizen",
        ]
        | None
    ) = None
    education_level: (
        Literal["pre-matric", "secondary", "undergraduate", "postgraduate"] | None
    ) = None
    course: str | None = Field(default=None, max_length=60)
    course_year: int | None = Field(default=None, ge=1, le=10)
    percentage: float | None = Field(default=None, ge=0, le=100)
    board_percentile: float | None = Field(default=None, ge=0, le=100)
    disability: bool | None = None
    bpl: bool | None = None
    residence_type: Literal["rural", "urban"] | None = None
    marital_status: Literal["single", "married", "widowed", "divorced"] | None = None
    children: int | None = Field(default=None, ge=0, le=30)
    land_acres: float | None = Field(default=None, ge=0, le=100000)
    boarding: Literal["hostel", "day scholar"] | None = None
    maharashtra_sc_pms_eligible: bool | None = None
    pmfby_notified_crop: bool | None = None
    pmfby_insurable_interest: bool | None = None
    bihar_bc_ebc: bool | None = None
    delhi_distress_pension_rules: bool | None = None
    rajasthan_anuprati_rules: bool | None = None
    indian_citizen: bool | None = None
    meets_bihar_pms_rules: bool | None = None
    owns_farmland: bool | None = None
    eligible_pmkisan_household: bool | None = None
    household_has_lpg: bool | None = None
    eligible_lpg_household: bool | None = None
    income_taxpayer: bool | None = None
    has_savings_account: bool | None = None
    notified_artisan: bool | None = None
    meets_artisan_program_rules: bool | None = None
    regular_course: bool | None = None
    has_other_scholarship: bool | None = None
    meets_csss_application_rules: bool | None = None


Value = str | int | float | bool


class Criterion(StrictModel):
    field: str
    check_key: SourceCheckKey | None = None
    op: Literal["eq", "in", "between", "lte", "gte", "exists", "not_in", "gt"]
    value: Value | list[Value] | None = None
    label: Text

    @model_validator(mode="after")
    def check_rule(self) -> Self:
        if self.field not in Profile.model_fields:
            raise ValueError(f"Unknown profile field {self.field}")
        if self.field == "source_checks":
            if (
                self.check_key is None
                or self.op != "eq"
                or type(self.value) is not bool
            ):
                raise ValueError(
                    "Source confirmations require a key and a yes/no comparison."
                )
            return self
        if self.check_key is not None:
            raise ValueError("Source confirmation keys only apply to source_checks.")
        if self.op == "exists":
            if self.value is not None:
                raise ValueError("exists does not take a comparison value")
            return self
        if self.op in {"in", "not_in", "between"}:
            if not isinstance(self.value, list) or not self.value:
                raise ValueError(f"{self.op} takes a nonempty list")
        elif self.value is None or isinstance(self.value, list):
            raise ValueError(f"{self.op} takes one value")
        values = self.value if isinstance(self.value, list) else [self.value]
        annotation = get_args(Profile.model_fields[self.field].annotation)[0]
        if self.op in {"between", "lte", "gte", "gt"}:
            if annotation not in {int, float} or any(
                type(value) not in {int, float} for value in values
            ):
                raise ValueError(
                    "Numeric comparison requires a numeric field and thresholds"
                )
        elif get_origin(annotation) is Literal:
            if any(value not in get_args(annotation) for value in values):
                raise ValueError("Use a valid choice for this profile field")
        elif annotation in {bool, str} and any(
            type(value) is not annotation for value in values
        ):
            raise ValueError("Comparison value does not match the profile field type")
        elif annotation in {int, float} and any(
            type(value) not in {int, float} for value in values
        ):
            raise ValueError("Comparison value must be numeric")
        if self.op == "between" and (len(values) != 2 or values[0] > values[1]):
            raise ValueError("between needs two ascending thresholds")
        return self


class Group(StrictModel):
    operator: Literal["and", "or"]
    rules: list[Criterion | Group] = Field(min_length=1)


class Document(StrictModel):
    id: str = Field(pattern=r"^[a-z0-9-]+$")
    label: Text
    guidance: Text


class Scheme(StrictModel):
    id: str = Field(pattern=r"^[a-z0-9-]+$")
    name: Text
    department: Text
    level: Literal["central", "state"]
    state: str | None = None
    categories: list[str] = Field(min_length=1)
    summary: Text
    benefits: Text
    benefit_type: Literal["cash", "subsidy", "loan", "insurance", "service", "pension"]
    benefit_amount: int | None = Field(default=None, ge=0)
    rules: Group
    documents: list[Document]
    steps: list[Text] = Field(min_length=1)
    application_mode: Literal["online", "offline", "both"]
    official_url: str
    source_url: str
    start_date: date | None = None
    deadline: date | Literal["always-open"] | None = None
    last_verified: date
    source_note: Text
    status: Literal["active", "closed", "upcoming", "verify-at-source"]

    @field_validator("official_url", "source_url")
    @classmethod
    def official_only(cls, value: str) -> str:
        url = urlsplit(value)
        if (
            url.scheme != "https"
            or not url.hostname
            or not url.hostname.endswith((".gov.in", ".nic.in"))
            or url.username is not None
            or url.password is not None
            or url.port not in (None, 443)
            or any(char.isspace() for char in value)
        ):
            raise ValueError("Use an HTTPS .gov.in or .nic.in URL.")
        return value

    @model_validator(mode="after")
    def check_dates_and_state(self) -> Self:
        if (self.level == "state") != bool(self.state):
            raise ValueError("Only state schemes have a state.")
        if (
            isinstance(self.deadline, date)
            and self.start_date
            and self.deadline < self.start_date
        ):
            raise ValueError("Deadline precedes the opening date.")
        if len({document.id for document in self.documents}) != len(self.documents):
            raise ValueError("Document IDs must be unique per scheme.")
        return self
