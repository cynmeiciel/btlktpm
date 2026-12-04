"""Errors raised through the runtime engine must not carry event data into the logs (NFR-4)."""

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from tests.conftest import DatabaseUrls
from tmc_attendance.bootstrap.config import Settings
from tmc_attendance.bootstrap.container import create_app_engine


def test_database_error_message_hides_statement_parameters(database_urls: DatabaseUrls) -> None:
    engine = create_app_engine(Settings(database_url=database_urls.app))
    try:
        with pytest.raises(DBAPIError) as exc_info, engine.connect() as connection:
            connection.execute(
                text("SELECT 1 / CAST(:zero AS integer), CAST(:private AS text)"),
                {"zero": 0, "private": "private-value"},
            )
    finally:
        engine.dispose()

    assert "private-value" not in str(exc_info.value)
