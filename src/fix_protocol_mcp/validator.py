from __future__ import annotations

from . import dictionary
from .wire import (
    FixParseError,
    compute_body_length,
    compute_checksum,
    split_fields,
)


def _field_label(tag: int) -> str:
    name = dictionary.field_name(tag)
    return f"{name}({tag})" if name else f"tag {tag}"


def validate(raw: str) -> dict:
    errors: list[str] = []
    warnings: list[str] = []

    try:
        fields = split_fields(raw)
    except FixParseError as exc:
        return {
            "valid": False,
            "msg_type": None,
            "msg_type_name": None,
            "errors": [f"Parse error: {exc}"],
            "warnings": [],
            "body_length": None,
            "checksum": None,
        }

    tags_in_order = [tag for tag, _ in fields]
    present = set(tags_in_order)
    first_value: dict[int, str] = {}
    for tag, value in fields:
        first_value.setdefault(tag, value)

    if tags_in_order[0] != 8:
        errors.append("BeginString(8) must be the first field.")
    if len(tags_in_order) < 2 or tags_in_order[1] != 9:
        errors.append("BodyLength(9) must be the second field.")
    if len(tags_in_order) < 3 or tags_in_order[2] != 35:
        errors.append("MsgType(35) must be the third field.")
    if tags_in_order[-1] != 10:
        errors.append("CheckSum(10) must be the final field.")

    for tag in dictionary.HEADER_TAGS:
        if tag not in present:
            errors.append(f"Missing required header field {_field_label(tag)}.")

    computed_len = compute_body_length(fields)
    body_length = {"computed": computed_len, "present": None, "ok": False}
    if 9 in first_value:
        raw_len = first_value[9]
        body_length["present"] = raw_len
        if raw_len.isdigit() and int(raw_len) == computed_len:
            body_length["ok"] = True
        else:
            errors.append(
                f"BodyLength(9)={raw_len} does not match computed length {computed_len}."
            )

    computed_sum = compute_checksum(fields)
    checksum = {"computed": computed_sum, "present": None, "ok": False}
    if 10 in first_value:
        raw_sum = first_value[10].zfill(3)
        checksum["present"] = raw_sum
        if raw_sum == computed_sum:
            checksum["ok"] = True
        else:
            errors.append(
                f"CheckSum(10)={raw_sum} does not match computed checksum {computed_sum}."
            )

    msg_type = first_value.get(35)
    msg_type_name = dictionary.msg_type_name(msg_type) if msg_type else None
    if msg_type is not None and msg_type_name is None:
        warnings.append(f"Unknown MsgType(35) value {msg_type!r}.")

    if msg_type is not None:
        for tag in dictionary.REQUIRED_FIELDS.get(msg_type, []):
            if tag not in present:
                errors.append(
                    f"{msg_type_name or msg_type} requires {_field_label(tag)}."
                )

        for group in dictionary.ONE_OF_FIELDS.get(msg_type, []):
            if not any(tag in present for tag in group):
                labels = " or ".join(_field_label(t) for t in group)
                errors.append(
                    f"{msg_type_name or msg_type} requires one of: {labels}."
                )

        for trigger_tag, trigger_value, required_tag in dictionary.CONDITIONAL_FIELDS.get(msg_type, []):
            if first_value.get(trigger_tag) == trigger_value and required_tag not in present:
                trigger_meaning = dictionary.enum_meaning(trigger_tag, trigger_value) or trigger_value
                errors.append(
                    f"{_field_label(trigger_tag)}={trigger_meaning} requires {_field_label(required_tag)}."
                )

    for tag, value in fields:
        entry = dictionary.field_info(tag)
        if entry and "enum" in entry and value not in entry["enum"]:
            warnings.append(
                f"{_field_label(tag)} has unrecognised value {value!r} "
                f"(not in the bundled enum for this field)."
            )

    return {
        "valid": len(errors) == 0,
        "msg_type": msg_type,
        "msg_type_name": msg_type_name,
        "errors": errors,
        "warnings": warnings,
        "body_length": body_length,
        "checksum": checksum,
    }


__all__ = ["validate"]
