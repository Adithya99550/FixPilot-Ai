"""Async/await sample project for FixPilot AI.

This project contains async/await bugs.
"""
import asyncio


async def fetch_data(url):
    """Fetch data from a URL.

    Args:
        url: The URL to fetch.

    Returns:
        The fetched data.
    """
    # Simulated async operation
    await asyncio.sleep(0.01)
    # Bug: returns a string instead of the expected dict
    return "data from " + url


async def process_item(item):
    """Process a single item asynchronously.

    Args:
        item: The item to process.

    Returns:
        The processed item.
    """
    await asyncio.sleep(0.01)
    # Bug: doesn't actually process - returns None
    item * 2
    # Missing return statement


async def fetch_multiple(urls):
    """Fetch data from multiple URLs concurrently.

    Args:
        urls: List of URLs.

    Returns:
        List of fetched data.
    """
    # Bug: doesn't await the gather - returns coroutine objects
    tasks = [fetch_data(url) for url in urls]
    return asyncio.gather(*tasks)


async def sequential_process(items):
    """Process items sequentially.

    Args:
        items: List of items.

    Returns:
        List of processed items.
    """
    results = []
    for item in items:
        # Bug: missing await - coroutine not executed
        result = process_item(item)
        results.append(result)
    return results


async def run_with_timeout(coro, timeout):
    """Run a coroutine with a timeout.

    Args:
        coro: Coroutine to run.
        timeout: Timeout in seconds.

    Returns:
        The result of the coroutine.

    Raises:
        asyncio.TimeoutError: If the coroutine times out.
    """
    # Bug: wrong function - should use asyncio.wait_for
    return await asyncio.wait(coro, timeout=timeout)


# Test file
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