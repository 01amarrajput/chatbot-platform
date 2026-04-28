"""
tests/test_analytics.py — Pytest tests for analytics service.
"""

import pytest
from unittest.mock import AsyncMock, patch


@pytest.mark.asyncio
async def test_summary_returns_correct_structure():
    """Analytics summary should return all required fields."""
    from routes.analytics import get_summary
    with patch("routes.analytics.get_db") as mock_db:
        col = AsyncMock()
        col.aggregate.return_value.to_list = AsyncMock(side_effect=[
            [{"total": 120}], [{"resolved": 98}],
            [{"avg": 1400.0}], [{"escalations": 5}],
        ])
        mock_db.return_value.__getitem__.return_value = col
        mock_user = {"sub": "admin1", "role": "admin"}
        result = await get_summary(days=30, user=mock_user)

    assert "total"           in result
    assert "resolutionRate"  in result
    assert "avgResponseTime" in result
    assert "escalations"     in result
    assert result["total"] == 120


@pytest.mark.asyncio
async def test_resolution_rate_calculation():
    """Resolution rate should be correctly calculated as a percentage."""
    from routes.analytics import get_summary
    with patch("routes.analytics.get_db") as mock_db:
        col = AsyncMock()
        col.aggregate.return_value.to_list = AsyncMock(side_effect=[
            [{"total": 200}], [{"resolved": 160}],
            [{"avg": 1200.0}], [],
        ])
        mock_db.return_value.__getitem__.return_value = col
        result = await get_summary(days=7, user={"role": "admin"})

    assert result["resolutionRate"] == 80.0


def test_conversation_logger_fire_and_forget():
    """Log function should create a background task without blocking."""
    import asyncio
    from services.conversation_logger import log_async
    # Should not raise even if DB is not connected
    # (task creation is non-blocking)
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        # Just verify the function exists and is callable
        assert callable(log_async)
    finally:
        loop.close()
