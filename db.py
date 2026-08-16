"""
Central database connection module.
Every other script imports `engine` from here so there is exactly
one place that knows how to talk to Postgres.
"""
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "procuresense")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")

DATABASE_URL = (
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?sslmode=require"
)


def get_engine(database_url: str = DATABASE_URL):
    """Create a SQLAlchemy engine. Pass a different URL to point at a test DB."""
    return create_engine(database_url, pool_pre_ping=True)


# Default engine used by the app scripts
engine = get_engine()