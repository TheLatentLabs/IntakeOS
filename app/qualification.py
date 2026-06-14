"""Rules engine: turn extracted fields into a tag (HOT/WARM/COLD/...).

Rules are simple boolean expressions over the extracted field names, evaluated
with simpleeval so a malicious/typo'd pack can't execute arbitrary code.
First matching rule wins; a `default` rule acts as the catch-all.
"""

from __future__ import annotations

from typing import Any

from simpleeval import EvalWithCompoundTypes

from .config import Pack


def qualify(fields: dict[str, Any], pack: Pack) -> tuple[str | None, str | None]:
    """Return (tag, matched_rule_expression)."""
    names = _eval_names(fields, pack)
    evaluator = EvalWithCompoundTypes(names=names)

    for rule in pack.qualification.rules:
        if rule.default is not None and rule.if_ is None:
            return rule.default, "default"
        if rule.if_:
            try:
                if evaluator.eval(rule.if_):
                    return rule.tag, rule.if_
            except Exception:  # noqa: BLE001 - a missing field => rule simply doesn't match
                continue
    return None, None


def _eval_names(fields: dict[str, Any], pack: Pack) -> dict[str, Any]:
    """Provide a value for every schema field so expressions never NameError.

    Missing fields get a type-appropriate empty value (0, "", []).
    """
    names: dict[str, Any] = {}
    for name, f in pack.extraction_schema.items():
        if name in fields:
            names[name] = fields[name]
        elif f.type == "number":
            names[name] = 0
        elif f.type == "array":
            names[name] = []
        else:
            names[name] = ""
    return names
