from fix_protocol_mcp import describe_tag
from fix_protocol_mcp import dictionary


def test_describe_known_enum_tag():
    info = describe_tag(54)
    assert info["known"] is True
    assert info["name"] == "Side"
    assert info["type"] == "CHAR"
    meanings = {v["value"]: v["meaning"] for v in info["values"]}
    assert meanings["1"] == "Buy"
    assert meanings["2"] == "Sell"


def test_describe_msgtype_tag_lists_message_names():
    info = describe_tag(35)
    meanings = {v["value"]: v["meaning"] for v in info["values"]}
    assert meanings["D"] == "NewOrderSingle"
    assert meanings["8"] == "ExecutionReport"


def test_describe_header_flag():
    assert describe_tag(8)["is_header"] is True


def test_describe_unknown_tag():
    info = describe_tag(987654)
    assert info["known"] is False
    assert info["name"] is None
    assert info["values"] is None


def test_reverse_name_lookup_is_case_insensitive():
    assert dictionary.tag_by_name("Symbol") == 55
    assert dictionary.tag_by_name("symbol") == 55
    assert dictionary.tag_by_name("nope") is None
