import pytest


@pytest.fixture(autouse=True)
def isolated_database(tmp_path, monkeypatch):
    database_path = (tmp_path / "test.sqlite3").as_posix()
    monkeypatch.setenv(
        "DATABASE_URL",
        f"sqlite+pysqlite:///{database_path}",
    )

    from backend.database.connection import (
        get_engine,
        get_session_factory,
        initialize_database,
    )
    from backend.services.reviewer_service import seed_reviewer_profiles

    get_session_factory.cache_clear()
    get_engine.cache_clear()
    initialize_database()
    with get_session_factory()() as session:
        seed_reviewer_profiles(session)

    yield

    engine = get_engine()
    engine.dispose()
    get_session_factory.cache_clear()
    get_engine.cache_clear()
