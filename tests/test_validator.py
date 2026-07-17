from fix_protocol_mcp import build, validate

LOGON = "8=FIX.4.2|9=65|35=A|49=SERVER|56=CLIENT|34=177|52=20090107-18:15:16|98=0|108=30|10=062|"

FIXED_TIME = "20240101-12:00:00"


def _order(drop=()):
    fields = {
        "ClOrdID": "ORD1",
        "Symbol": "AAPL",
        "Side": "Buy",
        "OrderQty": 100,
        "OrdType": "Limit",
        "Price": "150.25",
        "TransactTime": FIXED_TIME,
    }
    for key in drop:
        fields.pop(key, None)
    return build("D", fields, sending_time=FIXED_TIME)["message"]


def test_known_good_logon_is_valid():
    result = validate(LOGON)
    assert result["valid"] is True
    assert result["errors"] == []
    assert result["checksum"]["ok"] and result["body_length"]["ok"]
    assert result["msg_type_name"] == "Logon"


def test_built_order_is_valid():
    result = validate(_order())
    assert result["valid"] is True
    assert result["checksum"]["ok"] and result["body_length"]["ok"]


def test_detects_bad_checksum():
    tampered = LOGON.replace("10=062", "10=000")
    result = validate(tampered)
    assert result["valid"] is False
    assert result["checksum"]["ok"] is False
    assert any("CheckSum" in e for e in result["errors"])


def test_detects_bad_body_length():
    tampered = LOGON.replace("9=65", "9=99")
    result = validate(tampered)
    assert result["valid"] is False
    assert result["body_length"]["ok"] is False
    assert any("BodyLength" in e for e in result["errors"])


def test_missing_required_field_only_error():
    msg = _order(drop=["Side"])
    result = validate(msg)
    assert result["valid"] is False
    assert result["checksum"]["ok"] and result["body_length"]["ok"]
    assert any("Side" in e for e in result["errors"])


def test_conditional_price_required_for_limit():
    msg = _order(drop=["Price"])
    result = validate(msg)
    assert result["valid"] is False
    assert any("Price" in e for e in result["errors"])


def test_one_of_quantity_required():
    msg = build(
        "D",
        {"ClOrdID": "X", "Symbol": "AAPL", "Side": "Buy", "OrdType": "Market", "TransactTime": FIXED_TIME},
        sending_time=FIXED_TIME,
    )["message"]
    result = validate(msg)
    assert result["valid"] is False
    assert any("OrderQty" in e or "CashOrderQty" in e for e in result["errors"])


def test_field_ordering_enforced():
    result = validate("9=1|8=FIX.4.4|35=0|10=1|")
    assert result["valid"] is False
    assert any("BeginString(8) must be the first field" in e for e in result["errors"])
