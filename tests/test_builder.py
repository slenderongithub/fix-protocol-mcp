from fix_protocol_mcp import build, parse, validate

FIXED_TIME = "20240101-12:00:00"


def test_build_roundtrips_through_parse_and_validate():
    result = build(
        "NewOrderSingle",
        {
            "ClOrdID": "ORD1",
            "Symbol": "AAPL",
            "Side": "Buy",
            "OrderQty": 100,
            "OrdType": "Limit",
            "Price": "150.25",
            "TransactTime": FIXED_TIME,
        },
        sending_time=FIXED_TIME,
    )
    assert result["valid"] is True
    assert result["validation_errors"] == []

    parsed = parse(result["message"])
    assert parsed["msg_type"] == "D"
    assert parsed["msg_type_name"] == "NewOrderSingle"

    assert validate(result["message"])["valid"] is True


def test_build_maps_human_enum_labels_to_codes():
    result = build(
        "D",
        {"ClOrdID": "X", "Symbol": "AAPL", "Side": "Buy", "OrderQty": 10,
         "OrdType": "Market", "TransactTime": FIXED_TIME},
        sending_time=FIXED_TIME,
    )
    by_tag = {f["tag"]: f["value"] for f in result["fields"]}
    assert by_tag[54] == "1"
    assert by_tag[40] == "1"


def test_build_accepts_numeric_tags_and_names_interchangeably():
    by_name = build("D", {"Symbol": "MSFT"}, sending_time=FIXED_TIME)["message"]
    by_tag = build("D", {55: "MSFT"}, sending_time=FIXED_TIME)["message"]
    assert by_name == by_tag


def test_build_fills_header_and_trailer():
    result = build("0", {}, sending_time=FIXED_TIME)
    tags = [f["tag"] for f in result["fields"]]
    assert tags[0] == 8 and tags[1] == 9 and tags[2] == 35
    assert tags[-1] == 10
    assert result["checksum"] == validate(result["message"])["checksum"]["computed"]


def test_build_rejects_managed_tags():
    try:
        build("D", {"CheckSum": "000"}, sending_time=FIXED_TIME)
    except ValueError as exc:
        assert "managed" in str(exc).lower()
    else:
        raise AssertionError("expected ValueError for setting a managed tag")


def test_build_unknown_msgtype_raises():
    try:
        build("NotARealType", {}, sending_time=FIXED_TIME)
    except ValueError as exc:
        assert "Unknown MsgType" in str(exc)
    else:
        raise AssertionError("expected ValueError for unknown msg type")
