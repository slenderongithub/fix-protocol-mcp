import pytest

from fix_protocol_mcp import parse
from fix_protocol_mcp.wire import FixParseError

LOGON = "8=FIX.4.2|9=65|35=A|49=SERVER|56=CLIENT|34=177|52=20090107-18:15:16|98=0|108=30|10=062|"


def test_parse_reports_message_type():
    result = parse(LOGON)
    assert result["begin_string"] == "FIX.4.2"
    assert result["msg_type"] == "A"
    assert result["msg_type_name"] == "Logon"
    assert result["field_count"] == 10


def test_parse_decodes_enum_meaning():
    order = "8=FIX.4.4|9=1|35=D|54=1|40=2|10=1|"
    by_tag = {f["tag"]: f for f in parse(order)["fields"]}
    assert by_tag[54]["name"] == "Side"
    assert by_tag[54]["meaning"] == "Buy"
    assert by_tag[40]["meaning"] == "Limit"
    assert by_tag[35]["meaning"] == "NewOrderSingle"


def test_parse_flags_unknown_tags():
    result = parse("8=FIX.4.4|9=1|35=D|20001=custom|10=1|")
    assert 20001 in result["unknown_tags"]
    unknown = next(f for f in result["fields"] if f["tag"] == 20001)
    assert unknown["name"] is None


def test_parse_rejects_malformed():
    with pytest.raises(FixParseError):
        parse("this is not a fix message")
