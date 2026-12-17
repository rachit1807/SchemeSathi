from datetime import date

from app.services.catalog import catalog
from app.services.deadlines import india_today


def main() -> None:
    today = india_today()
    for scheme in catalog().values():
        if isinstance(scheme.deadline, date) and scheme.deadline < today:
            print(f"{scheme.id}: deadline passed ({scheme.deadline})")
        age = (today - scheme.last_verified).days
        if age > 90:
            print(f"{scheme.id}: official source review is {age} days old")


if __name__ == "__main__":
    main()
