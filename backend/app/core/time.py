from datetime import UTC, datetime


def utcnow() -> datetime:
    """Naive UTC now (not `datetime.utcnow`, which is deprecated).

    SQLite has no real timezone-aware column type — SQLAlchemy round-trips
    values through it as naive regardless of what's written — so every
    stored timestamp here is kept naive-but-UTC for consistent comparisons.
    """
    return datetime.now(UTC).replace(tzinfo=None)
