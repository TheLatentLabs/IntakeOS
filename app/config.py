"""Loads the per-client config "pack" and runtime settings.

A pack fully describes one client: what to extract, how to qualify, and the
confidence gate. New client = new file, no code changes.
"""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, Field, field_validator

FieldType = Literal["string", "number", "array"]

# Generic fallback matchers the engine knows how to run without an LLM.
# A pack opts a field into one; the engine has NO vertical-specific knowledge.
MatcherType = Literal["email", "phone", "title_line", "keywords", "number"]


class SchemaField(BaseModel):
    type: FieldType = "string"
    required: bool = False
    items: str | None = None  # element type for arrays
    description: str | None = None

    # --- no-LLM fallback hints (optional, per field) ---
    match: MatcherType | None = None
    options: list[str] | None = None  # candidate values for the `keywords` matcher
    near: list[str] | None = None     # anchor word(s) for the `number` matcher

    @field_validator("near", mode="before")
    @classmethod
    def _listify_near(cls, v: Any) -> Any:
        return [v] if isinstance(v, str) else v


class QualificationRule(BaseModel):
    # A rule is either a conditional ({if, tag}) or a default ({default}).
    if_: str | None = Field(default=None, alias="if")
    tag: str | None = None
    default: str | None = None

    model_config = {"populate_by_name": True}


class Qualification(BaseModel):
    rules: list[QualificationRule] = Field(default_factory=list)


class Pack(BaseModel):
    client: str
    extraction_schema: dict[str, SchemaField]
    confidence_threshold: float = 0.85
    qualification: Qualification = Field(default_factory=Qualification)

    @field_validator("extraction_schema")
    @classmethod
    def _non_empty_schema(cls, v: dict[str, SchemaField]) -> dict[str, SchemaField]:
        if not v:
            raise ValueError("extraction_schema must define at least one field")
        return v

    @property
    def required_fields(self) -> list[str]:
        return [name for name, f in self.extraction_schema.items() if f.required]


class Settings(BaseModel):
    pack_path: str
    model: str | None = None
    api_key: str | None = None


def load_pack(path: str | Path) -> Pack:
    raw: dict[str, Any] = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return Pack.model_validate(raw)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings(
        pack_path=os.getenv("INTAKEOS_PACK", "packs/recruiting.yaml"),
        model=os.getenv("INTAKEOS_MODEL") or None,
        api_key=os.getenv("INTAKEOS_API_KEY") or None,
    )


@lru_cache(maxsize=1)
def get_pack() -> Pack:
    return load_pack(get_settings().pack_path)
