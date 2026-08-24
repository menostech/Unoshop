import os
import sys

from sqlalchemy import select

from app.core.config import Settings
from app.core.db import Base, build_engine, build_sessionmaker
from app.core.security import hash_password
from app.models.user import User


def seed_admin() -> None:
    settings = Settings()
    admin_email = os.environ.get("ADMIN_EMAIL")
    admin_password = os.environ.get("ADMIN_PASSWORD")

    if not admin_email or not admin_password:
        print(
            "Error: ADMIN_EMAIL and ADMIN_PASSWORD environment variables are required.",
            file=sys.stderr,
        )
        sys.exit(1)

    engine = build_engine(settings.database_url)
    Base.metadata.create_all(engine)
    sessionmaker = build_sessionmaker(engine)

    with sessionmaker() as session:
        existing = session.scalar(select(User).where(User.email == admin_email))
        if existing:
            print(f"Admin user already exists: {admin_email}")
            return

        admin = User(
            email=admin_email,
            password_hash=hash_password(admin_password),
            role="admin",
        )
        session.add(admin)
        session.commit()
        print(f"Created admin user: {admin_email}")


if __name__ == "__main__":
    seed_admin()
