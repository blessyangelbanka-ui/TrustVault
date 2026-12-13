
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings


# Use SQLite temporarily for local development.
# Later, we will connect Supabase PostgreSQL.
DATABASE_URL = settings.DATABASE_URL or "sqlite:///./trustvault.db"

if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgres://", "postgresql+psycopg://", 1
    )
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgresql://", "postgresql+psycopg://", 1
    )


# Configure database connection.
engine_options = {
    "pool_pre_ping": True
}

# SQLite requires this option for FastAPI development.
if DATABASE_URL.startswith("sqlite"):
    engine_options["connect_args"] = {
        "check_same_thread": False
    }


engine = create_engine(
    DATABASE_URL,
    **engine_options
)


# Create a database session factory.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


# Provide database sessions to API endpoints.
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
