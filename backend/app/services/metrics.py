from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session

from app.models import CatalogMetric


def bump(db: Session, metrics: list[tuple[str, str, int]]) -> None:
    if not metrics:
        return
    insert = sqlite_insert if db.get_bind().dialect.name == "sqlite" else pg_insert
    statement = insert(CatalogMetric).values(
        [{"kind": kind, "key": key, "count": count} for kind, key, count in metrics]
    )
    db.execute(
        statement.on_conflict_do_update(
            index_elements=["kind", "key"],
            set_={"count": CatalogMetric.count + statement.excluded.count},
        )
    )
    db.commit()
