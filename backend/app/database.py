import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

raw_db_url = os.getenv("DATABASE_URL")

if raw_db_url:
    # SQLAlchemy 2.x requires postgresql:// instead of postgres://
    DATABASE_URL = raw_db_url.replace("postgres://", "postgresql://", 1)
elif os.getenv("VERCEL"):
    # Vercel serverless filesystem is read-only except /tmp (ephemeral fallback if DATABASE_URL is not set)
    DATABASE_URL = "sqlite:////tmp/meditwin.db"
else:
    DATABASE_URL = "sqlite:///./meditwin.db"

is_sqlite = DATABASE_URL.startswith("sqlite")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if is_sqlite else {},
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
