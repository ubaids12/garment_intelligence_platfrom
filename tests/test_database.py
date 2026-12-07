import pytest

from backend.database.connection import get_database_url


def test_postgres_connection_url_uses_psycopg_driver(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://dev@db.invalid/garment_test?sslmode=require",
    )

    assert get_database_url() == (
        "postgresql+psycopg://dev@db.invalid/garment_test?sslmode=require"
    )


def test_legacy_postgres_scheme_is_normalized(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgres://dev@db.invalid/garment_test",
    )

    assert get_database_url() == (
        "postgresql+psycopg://dev@db.invalid/garment_test"
    )


def test_missing_database_url_is_an_explicit_configuration_error(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(RuntimeError, match="DATABASE_URL is not configured"):
        get_database_url()
