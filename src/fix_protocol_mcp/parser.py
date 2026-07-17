from __future__ import annotations

from dataclasses import asdict, dataclass

from . import dictionary
from .wire import FixParseError, split_fields


@dataclass
class FixField:
    tag: int
    name: str | None
    value: str
    meaning: str | None


def parse(raw: str) -> dict:
    raw_fields = split_fields(raw)

    decoded: list[FixField] = []
    first_by_tag: dict[int, str] = {}
    for tag, value in raw_fields:
        name = dictionary.field_name(tag)
        meaning = dictionary.enum_meaning(tag, value)
        decoded.append(FixField(tag=tag, name=name, value=value, meaning=meaning))
        first_by_tag.setdefault(tag, value)

    msg_type_value = first_by_tag.get(35)
    return {
        "begin_string": first_by_tag.get(8),
        "msg_type": msg_type_value,
        "msg_type_name": dictionary.msg_type_name(msg_type_value) if msg_type_value else None,
        "field_count": len(decoded),
        "unknown_tags": sorted({f.tag for f in decoded if f.name is None}),
        "fields": [asdict(f) for f in decoded],
    }


__all__ = ["parse", "FixField", "FixParseError"]
