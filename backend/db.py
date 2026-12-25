"""Open simple PostgreSQL connections using settings from the project .env file."""

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def get_connection():
    """Return a psycopg connection with dictionary-style rows."""
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "search_engine"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
        row_factory=dict_row,
    )


def execute_query(query: str, parameters: tuple = ()):
    """Run one SQL statement and return its fetched rows when present."""
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, parameters)
            if cursor.description is not None:
                return cursor.fetchall()
            return []
