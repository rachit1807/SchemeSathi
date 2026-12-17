from argparse import ArgumentParser

from app.services.catalog import catalog
from app.services.deadlines import india_today


def main() -> None:
    parser = ArgumentParser(description="Validate the SchemeSathi seed catalog.")
    parser.add_argument(
        "--launch",
        action="store_true",
        help="Check public-launch coverage and freshness.",
    )
    args = parser.parse_args()
    schemes = catalog()
    print(f"Validated {len(schemes)} official-source scheme entries.")
    if not args.launch:
        return
    if len(schemes) < 80:
        parser.error(
            f"The release brief requires 80 schemes. The current seed contains {len(schemes)}."
        )
    today = india_today()
    stale = [
        scheme.id
        for scheme in schemes.values()
        if not 0 <= (today - scheme.last_verified).days <= 90
    ]
    if stale:
        parser.error("Review the official sources for: " + ", ".join(stale))


if __name__ == "__main__":
    main()
