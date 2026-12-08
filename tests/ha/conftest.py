"""Fixtures for the Home Assistant integration tests."""

from collections.abc import Generator

import pytest


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(
    enable_custom_integrations: Generator[None, None, None],
) -> Generator[None, None, None]:
    """Enable custom integrations from custom_components/ for all tests."""
    yield enable_custom_integrations
