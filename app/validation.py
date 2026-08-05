from __future__ import annotations

from typing import Any


EDITABLE_USER_FIELDS = {"name", "age", "address"}


def validate_create_or_put_payload(payload: Any) -> tuple[dict[str, Any] | None, str | None]:
    if not isinstance(payload, dict):
        return None, "Request body must be a JSON object."

    provided_fields = set(payload)
    missing_fields = EDITABLE_USER_FIELDS - provided_fields
    unexpected_fields = provided_fields - EDITABLE_USER_FIELDS

    if missing_fields:
        return None, f"Missing required field(s): {', '.join(sorted(missing_fields))}."
    if unexpected_fields:
        return None, f"Unexpected field(s): {', '.join(sorted(unexpected_fields))}."

    return _validate_user_fields(payload)


def validate_patch_payload(payload: Any) -> tuple[dict[str, Any] | None, str | None]:
    if not isinstance(payload, dict):
        return None, "Request body must be a JSON object."
    if not payload:
        return None, "At least one field is required."

    unexpected_fields = set(payload) - EDITABLE_USER_FIELDS
    if unexpected_fields:
        return None, f"Unexpected field(s): {', '.join(sorted(unexpected_fields))}."

    return _validate_user_fields(payload)


def _validate_user_fields(payload: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
    validated = {}

    if "name" in payload:
        name = payload["name"]
        if not isinstance(name, str) or not name.strip():
            return None, "'name' must be a non-empty string."
        validated["name"] = name.strip()

    if "address" in payload:
        address = payload["address"]
        if not isinstance(address, str) or not address.strip():
            return None, "'address' must be a non-empty string."
        validated["address"] = address.strip()

    if "age" in payload:
        age = payload["age"]
        if isinstance(age, bool) or not isinstance(age, int) or not 0 <= age <= 150:
            return None, "'age' must be an integer between 0 and 150."
        validated["age"] = age

    return validated, None
