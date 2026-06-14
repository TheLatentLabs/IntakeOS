"""Shared fixtures.

The store is a process-level singleton and config loaders are cached, so we
reset both between tests to keep them isolated.
"""

from __future__ import annotations

import pytest

from app.config import Pack, load_pack
from app.store import store

PACK_PATH = "packs/recruiting.yaml"


@pytest.fixture(autouse=True)
def _clean_store():
    store._leads.clear()
    store._by_hash.clear()
    yield
    store._leads.clear()
    store._by_hash.clear()


@pytest.fixture
def pack() -> Pack:
    return load_pack(PACK_PATH)


@pytest.fixture
def real_estate_pack() -> Pack:
    return load_pack("packs/real_estate.yaml")


REAL_ESTATE_LEAD = (
    "Anil Kumar\n"
    "anil.kumar@example.com\n"
    "+91 99887 76655\n"
    "Looking for a villa in Whitefield. Budget is 12000000. "
    "Want to move immediately.\n"
)


@pytest.fixture
def real_estate_lead() -> str:
    return REAL_ESTATE_LEAD


STRONG_RESUME = (
    "Priya Sharma\n"
    "priya.sharma@example.com\n"
    "+91 98765 43210\n"
    "Senior Software Engineer with 6 years of experience.\n"
    "Skills: Java, Spring Boot, AWS, Docker, Kafka, PostgreSQL\n"
    "Expected salary: 28 LPA\n"
)

JUNIOR_RESUME = (
    "Rahul Verma\n"
    "rahul.verma@example.com\n"
    "+91 90000 11111\n"
    "Junior Developer with 3 years of experience.\n"
    "Skills: Python, Django, PostgreSQL\n"
)

SPARSE_MESSAGE = "Hi, I'm interested in the opening. Details attached. Thanks!"


@pytest.fixture
def strong_resume() -> str:
    return STRONG_RESUME


@pytest.fixture
def junior_resume() -> str:
    return JUNIOR_RESUME


@pytest.fixture
def sparse_message() -> str:
    return SPARSE_MESSAGE
