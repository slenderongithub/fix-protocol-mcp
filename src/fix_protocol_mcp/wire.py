from __future__ import annotations

from .dictionary import SOH

DELIMITERS = (SOH, "|", "^")


class FixParseError(ValueError):
    pass


def detect_delimiter(raw: str) -> str:
    for delim in DELIMITERS:
        if delim in raw:
            return delim
    raise FixParseError("No FIX field delimiter found (expected SOH, '|', or '^').")


def split_fields(raw: str) -> list[tuple[int, str]]:
    raw = raw.strip()
    if not raw:
        raise FixParseError("Empty message.")
    delim = detect_delimiter(raw)
    fields: list[tuple[int, str]] = []
    for part in raw.split(delim):
        if part == "":
            continue
        if "=" not in part:
            raise FixParseError(f"Malformed field, no '=' separator: {part!r}")
        tag_str, value = part.split("=", 1)
        tag_str = tag_str.strip()
        if not tag_str.isdigit():
            raise FixParseError(f"Non-numeric tag: {tag_str!r}")
        fields.append((int(tag_str), value))
    if not fields:
        raise FixParseError("No fields found after splitting.")
    return fields


def canonical_bytes(fields: list[tuple[int, str]]) -> str:
    return "".join(f"{tag}={value}{SOH}" for tag, value in fields)


def _byte_len(text: str) -> int:
    return len(text.encode("utf-8"))


def compute_body_length(fields: list[tuple[int, str]]) -> int:
    body = [(tag, value) for tag, value in fields if tag not in (8, 9, 10)]
    return _byte_len(canonical_bytes(body))


def compute_checksum(fields: list[tuple[int, str]]) -> str:
    body = [(tag, value) for tag, value in fields if tag != 10]
    total = sum(canonical_bytes(body).encode("utf-8")) % 256
    return f"{total:03d}"
