"""Tests for the async functions."""

import pytest
import asyncio

from async_ops import fetch_data, process_item, fetch_multiple, sequential_process, run_with_timeout


@pytest.mark.asyncio
async def test_fetch_data():
    """Fetching data works."""
    result = await fetch_data("http://example.com")
    assert result == "data from http://example.com"


@pytest.mark.asyncio
async def test_process_item():
    """Processing item works."""
    result = await process_item(5)
    assert result == 10


@pytest.mark.asyncio
async def test_fetch_multiple():
    """Fetching multiple works."""
    urls = ["http://a.com", "http://b.com"]
    results = await fetch_multiple(urls)
    assert len(results) == 2
    assert all("data from" in r for r in results)


@pytest.mark.asyncio
async def test_sequential_process():
    """Sequential processing works."""
    items = [1, 2, 3]
    results = await sequential_process(items)
    assert results == [2, 4, 6]


@pytest.mark.asyncio
async def test_run_with_timeout():
    """Running with timeout works."""
    async def slow():
        await asyncio.sleep(0.1)
        return "done"

    result = await run_with_timeout(slow(), timeout=1.0)
    assert result == "done"