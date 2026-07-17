from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from . import builder, dictionary, parser, validator
from .wire import FixParseError

mcp = FastMCP("fix-protocol-mcp")


@mcp.tool()
def parse_fix_message(message: str) -> dict:
    """Decode a raw FIX message (SOH, '|', or '^' delimited) into tag/name/value/meaning fields."""
    try:
        return parser.parse(message)
    except FixParseError as exc:
        return {"error": str(exc)}


@mcp.tool()
def validate_fix_message(message: str) -> dict:
    """Validate a FIX message: field order, header, BodyLength/CheckSum, and required fields per MsgType."""
    return validator.validate(message)


@mcp.tool()
def build_fix_message(
    msg_type: str,
    fields: dict[str, Any] | None = None,
    begin_string: str = "FIX.4.4",
    sender_comp_id: str = "SENDER",
    target_comp_id: str = "TARGET",
    msg_seq_num: int = 1,
    sending_time: str | None = None,
) -> dict:
    """Build a FIX message from field names/values (e.g. Side='Buy'). BodyLength and CheckSum are computed."""
    try:
        return builder.build(
            msg_type,
            fields,
            begin_string=begin_string,
            sender_comp_id=sender_comp_id,
            target_comp_id=target_comp_id,
            msg_seq_num=msg_seq_num,
            sending_time=sending_time,
        )
    except ValueError as exc:
        return {"error": str(exc)}


@mcp.tool()
def explain_fix_tag(tag: int) -> dict:
    """Look up a FIX tag's field name, data type, and enumerated values."""
    return dictionary.describe_tag(tag)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
