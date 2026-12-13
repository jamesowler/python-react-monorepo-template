from datetime import UTC, datetime, timedelta, timezone

import pytest
from sqlalchemy import literal, select
from sqlalchemy.exc import StatementError
from sqlalchemy.ext.asyncio import AsyncSession

from __PACKAGE_NAME__.db.base import UTCDateTime


async def test_sqlite_preserves_instant(db_session: AsyncSession) -> None:
    local = datetime(2026, 6, 12, 9, 30, tzinfo=timezone(timedelta(hours=12)))
    restored = await db_session.scalar(select(literal(local, type_=UTCDateTime())))
    assert restored is not None
    assert restored == datetime(2026, 6, 11, 21, 30, tzinfo=UTC)
    assert restored.tzinfo is UTC


async def test_naive_time_rejected(db_session: AsyncSession) -> None:
    with pytest.raises(StatementError, match="timezone-aware"):
        await db_session.scalar(select(literal(datetime(2026, 6, 12), type_=UTCDateTime())))
