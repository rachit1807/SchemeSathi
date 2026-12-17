"""Promote an existing account using the deployment database connection."""

import argparse

from sqlalchemy import select

from app.models import Account, SessionLocal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("email")
    arguments = parser.parse_args()
    with SessionLocal.begin() as db:
        account = db.scalar(
            select(Account).where(Account.email == arguments.email.strip().lower())
        )
        if account is None:
            parser.error("Register the account through the SchemeSathi app first.")
        account.role = "admin"
    print("Administrator access assigned.")


if __name__ == "__main__":
    main()
