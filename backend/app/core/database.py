import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from app.core.config import settings

# 1. Normalize Database URL for PostgreSQL / Neon / Supabase compatibility
# (PostgreSQL drivers require 'postgresql://' or 'postgresql+psycopg2://' rather than 'postgres://')
raw_db_url = settings.DATABASE_URL
if raw_db_url.startswith("postgres://"):
    raw_db_url = raw_db_url.replace("postgres://", "postgresql://", 1)

# 2. Production Safety Guard: Prevent silent SQLite fallback in production
is_production = settings.ENVIRONMENT.lower() in ["production", "prod"]
if is_production and raw_db_url.startswith("sqlite"):
    raise RuntimeError(
        "FATAL: Production environment cannot use SQLite. "
        "DATABASE_URL must be configured to point to a valid PostgreSQL instance."
    )

# 3. Configure connection engine based on dialect
connect_args = {}
engine_kwargs = {
    "pool_pre_ping": True,
}

if raw_db_url.startswith("sqlite"):
    connect_args["check_same_thread"] = False
    engine_kwargs["connect_args"] = connect_args
else:
    # PostgreSQL / Neon configuration
    engine_kwargs["pool_size"] = 10
    engine_kwargs["max_overflow"] = 20
    engine_kwargs["pool_recycle"] = 300

engine = create_engine(raw_db_url, **engine_kwargs)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
