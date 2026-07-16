from __future__ import annotations

from typing import Any


PROFILE_SCHEMA_VERSION = 1
REQUIRED_PROFILE_FIELDS = {
    "schema_version": int,
    "source": str,
    "parser": str,
    "document": dict,
    "grant_context": dict,
    "style": dict,
    "preferred_terms": list,
    "avoid_terms": list,
    "replacements": dict,
    "corpus_terms": list,
}
REQUIRED_CONTEXT_FIELDS = ("funder", "programme", "application_id", "domain", "observed_sections")


def validate_profile(profile: Any) -> list[str]:
    if not isinstance(profile, dict):
        return ["profile must be a JSON object"]
    errors: list[str] = []
    if type(profile.get("schema_version")) is not int or profile.get("schema_version") != PROFILE_SCHEMA_VERSION:
        errors.append(f"profile schema_version must be {PROFILE_SCHEMA_VERSION}")
    for field, expected_type in REQUIRED_PROFILE_FIELDS.items():
        if field not in profile:
            errors.append(f"profile missing field: {field}")
        elif expected_type is int and type(profile[field]) is not int:
            errors.append(f"profile field {field} must be {expected_type.__name__}")
        elif expected_type is not int and not isinstance(profile[field], expected_type):
            errors.append(f"profile field {field} must be {expected_type.__name__}")
    context = profile.get("grant_context")
    if isinstance(context, dict):
        for field in REQUIRED_CONTEXT_FIELDS:
            value = context.get(field)
            if field == "observed_sections":
                if not isinstance(value, list):
                    errors.append("profile grant_context.observed_sections must be list")
            elif not isinstance(value, str) or not value.strip():
                errors.append(f"profile grant_context.{field} must be a non-empty string")
    return errors


def require_profile(profile: Any) -> dict[str, Any]:
    errors = validate_profile(profile)
    if errors:
        raise ValueError("; ".join(errors))
    return profile
