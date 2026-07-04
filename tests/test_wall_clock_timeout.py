from __future__ import annotations

import asyncio

import pytest

from config import STATUS_TIMEOUT
from flipkart_deal_tag_scraper import scrape_one_fsn


def test_scrape_one_fsn_returns_timeout_when_inner_work_exceeds_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    async def slow_inner(*_args: object, **_kwargs: object) -> None:
        await asyncio.sleep(5)

    monkeypatch.setattr("flipkart_deal_tag_scraper._scrape_one_fsn_inner", slow_inner)

    async def run() -> None:
        semaphore = asyncio.Semaphore(1)
        result = await scrape_one_fsn(
            context=None,
            fsn="TESTFSN123456789",
            semaphore=semaphore,
            debug=False,
            retries=0,
            per_fsn_timeout_s=1,
        )

        assert result.status == STATUS_TIMEOUT
        assert result.reason == "scrape wall-clock timeout"
        assert result.fsn == "TESTFSN123456789"

    asyncio.run(run())
