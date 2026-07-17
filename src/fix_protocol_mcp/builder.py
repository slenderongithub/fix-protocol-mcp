from __future__ import annotations

from datetime import datetime, timezone

from . import dictionary, validator
from .dictionary import SOH
from .wire import canonical_bytes, compute_body_length, compute_checksum

_SESSION_ORDER = [49, 56, 34, 52]
_MANAGED = {8, 9, 10, 35}


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d-%H:%M:%S")


def _resolve_tag(key) -> int:
    if isinstance(key, int):
        return key
    key = str(key).strip()
    if key.isdigit():
        return int(key)
    tag = dictionary.tag_by_name(key)
    if tag is None:
        raise ValueError(f"Unknown FIX field name or tag: {key!r}")
    return tag


def _encode_value(tag: int, value) -> str:
    text = str(value)
    entry = dictionary.field_info(tag)
    if entry and "enum" in entry:
        if text in entry["enum"]:
            return text
        for code, meaning in entry["enum"].items():
            if meaning.lower() == text.lower():
                return code
    return text


def build(
    msg_type: str,
    fields: dict | None = None,
    *,
    begin_string: str = "FIX.4.4",
    sender_comp_id: str = "SENDER",
    target_comp_id: str = "TARGET",
    msg_seq_num: int = 1,
    sending_time: str | None = None,
) -> dict:
    if msg_type not in dictionary.MSG_TYPES:
        resolved = next((code for code, name in dictionary.MSG_TYPES.items()
                         if name.lower() == str(msg_type).lower()), None)
        if resolved is None:
            raise ValueError(f"Unknown MsgType: {msg_type!r}")
        msg_type = resolved

    body: dict[int, str] = {}
    for key, value in (fields or {}).items():
        tag = _resolve_tag(key)
        if tag in _MANAGED:
            raise ValueError(f"{dictionary.field_name(tag)}({tag}) is managed automatically; do not set it.")
        body[tag] = _encode_value(tag, value)

    session = {
        49: body.pop(49, sender_comp_id),
        56: body.pop(56, target_comp_id),
        34: body.pop(34, str(msg_seq_num)),
        52: body.pop(52, sending_time or _utc_now()),
    }

    ordered: list[tuple[int, str]] = [(35, msg_type)]
    ordered += [(tag, session[tag]) for tag in _SESSION_ORDER]
    ordered += [(tag, body[tag]) for tag in sorted(body)]

    with_begin = [(8, begin_string)] + ordered
    body_len = compute_body_length(with_begin)
    full = [(8, begin_string), (9, str(body_len))] + ordered
    checksum = compute_checksum(full)
    full.append((10, checksum))

    message = canonical_bytes(full)
    result = validator.validate(message)
    return {
        "message": message,
        "pretty": message.replace(SOH, "|"),
        "fields": [
            {"tag": tag, "name": dictionary.field_name(tag), "value": value}
            for tag, value in full
        ],
        "body_length": body_len,
        "checksum": checksum,
        "valid": result["valid"],
        "validation_errors": result["errors"],
    }


__all__ = ["build"]
