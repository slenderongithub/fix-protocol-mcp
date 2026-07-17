from __future__ import annotations

SOH = "\x01"

HEADER_TAGS = [8, 9, 35, 49, 56, 34, 52]
TRAILER_TAGS = [10]

FIELDS: dict[int, dict] = {
    1: {"name": "Account", "type": "STRING"},
    6: {"name": "AvgPx", "type": "PRICE"},
    7: {"name": "BeginSeqNo", "type": "SEQNUM"},
    8: {"name": "BeginString", "type": "STRING"},
    9: {"name": "BodyLength", "type": "LENGTH"},
    10: {"name": "CheckSum", "type": "STRING"},
    11: {"name": "ClOrdID", "type": "STRING"},
    14: {"name": "CumQty", "type": "QTY"},
    15: {"name": "Currency", "type": "CURRENCY"},
    16: {"name": "EndSeqNo", "type": "SEQNUM"},
    17: {"name": "ExecID", "type": "STRING"},
    18: {"name": "ExecInst", "type": "MULTIPLEVALUESTRING"},
    19: {"name": "ExecRefID", "type": "STRING"},
    21: {
        "name": "HandlInst",
        "type": "CHAR",
        "enum": {
            "1": "AutomatedExecutionNoIntervention",
            "2": "AutomatedExecutionInterventionOK",
            "3": "ManualOrderBestExecution",
        },
    },
    22: {
        "name": "SecurityIDSource",
        "type": "STRING",
        "enum": {
            "1": "CUSIP",
            "2": "SEDOL",
            "3": "QUIK",
            "4": "ISIN",
            "5": "RIC",
            "6": "ISO_CurrencyCode",
            "8": "ExchangeSymbol",
        },
    },
    31: {"name": "LastPx", "type": "PRICE"},
    32: {"name": "LastQty", "type": "QTY"},
    34: {"name": "MsgSeqNum", "type": "SEQNUM"},
    35: {"name": "MsgType", "type": "STRING"},
    36: {"name": "NewSeqNo", "type": "SEQNUM"},
    37: {"name": "OrderID", "type": "STRING"},
    38: {"name": "OrderQty", "type": "QTY"},
    39: {
        "name": "OrdStatus",
        "type": "CHAR",
        "enum": {
            "0": "New",
            "1": "PartiallyFilled",
            "2": "Filled",
            "3": "DoneForDay",
            "4": "Canceled",
            "5": "Replaced",
            "6": "PendingCancel",
            "7": "Stopped",
            "8": "Rejected",
            "9": "Suspended",
            "A": "PendingNew",
            "B": "Calculated",
            "C": "Expired",
            "D": "AcceptedForBidding",
            "E": "PendingReplace",
        },
    },
    40: {
        "name": "OrdType",
        "type": "CHAR",
        "enum": {
            "1": "Market",
            "2": "Limit",
            "3": "Stop",
            "4": "StopLimit",
            "5": "MarketOnClose",
            "6": "WithOrWithout",
            "7": "LimitOrBetter",
            "8": "LimitWithOrWithout",
            "9": "OnBasis",
            "P": "Pegged",
        },
    },
    41: {"name": "OrigClOrdID", "type": "STRING"},
    43: {"name": "PossDupFlag", "type": "BOOLEAN", "enum": {"Y": "PossibleDuplicate", "N": "OriginalTransmission"}},
    44: {"name": "Price", "type": "PRICE"},
    45: {"name": "RefSeqNum", "type": "SEQNUM"},
    48: {"name": "SecurityID", "type": "STRING"},
    49: {"name": "SenderCompID", "type": "STRING"},
    50: {"name": "SenderSubID", "type": "STRING"},
    52: {"name": "SendingTime", "type": "UTCTIMESTAMP"},
    54: {
        "name": "Side",
        "type": "CHAR",
        "enum": {
            "1": "Buy",
            "2": "Sell",
            "3": "BuyMinus",
            "4": "SellPlus",
            "5": "SellShort",
            "6": "SellShortExempt",
            "7": "Undisclosed",
            "8": "Cross",
            "9": "CrossShort",
            "A": "CrossShortExempt",
            "B": "AsDefined",
            "C": "Opposite",
        },
    },
    55: {"name": "Symbol", "type": "STRING"},
    56: {"name": "TargetCompID", "type": "STRING"},
    57: {"name": "TargetSubID", "type": "STRING"},
    58: {"name": "Text", "type": "STRING"},
    59: {
        "name": "TimeInForce",
        "type": "CHAR",
        "enum": {
            "0": "Day",
            "1": "GoodTillCancel",
            "2": "AtTheOpening",
            "3": "ImmediateOrCancel",
            "4": "FillOrKill",
            "5": "GoodTillCrossing",
            "6": "GoodTillDate",
            "7": "AtTheClose",
        },
    },
    60: {"name": "TransactTime", "type": "UTCTIMESTAMP"},
    63: {"name": "SettlType", "type": "STRING"},
    64: {"name": "SettlDate", "type": "LOCALMKTDATE"},
    75: {"name": "TradeDate", "type": "LOCALMKTDATE"},
    97: {"name": "PossResend", "type": "BOOLEAN", "enum": {"Y": "PossibleResend", "N": "OriginalTransmission"}},
    98: {
        "name": "EncryptMethod",
        "type": "INT",
        "enum": {
            "0": "None",
            "1": "PKCS",
            "2": "DES",
            "3": "PKCS/DES",
            "4": "PGP/DES",
            "5": "PGP/DES-MD5",
        },
    },
    99: {"name": "StopPx", "type": "PRICE"},
    100: {"name": "ExDestination", "type": "EXCHANGE"},
    108: {"name": "HeartBtInt", "type": "INT"},
    110: {"name": "MinQty", "type": "QTY"},
    111: {"name": "MaxFloor", "type": "QTY"},
    112: {"name": "TestReqID", "type": "STRING"},
    114: {"name": "LocateReqd", "type": "BOOLEAN"},
    115: {"name": "OnBehalfOfCompID", "type": "STRING"},
    116: {"name": "OnBehalfOfSubID", "type": "STRING"},
    120: {"name": "SettlCurrency", "type": "CURRENCY"},
    122: {"name": "OrigSendingTime", "type": "UTCTIMESTAMP"},
    126: {"name": "ExpireTime", "type": "UTCTIMESTAMP"},
    128: {"name": "DeliverToCompID", "type": "STRING"},
    141: {"name": "ResetSeqNumFlag", "type": "BOOLEAN"},
    150: {
        "name": "ExecType",
        "type": "CHAR",
        "enum": {
            "0": "New",
            "3": "DoneForDay",
            "4": "Canceled",
            "5": "Replaced",
            "6": "PendingCancel",
            "7": "Stopped",
            "8": "Rejected",
            "9": "Suspended",
            "A": "PendingNew",
            "B": "Calculated",
            "C": "Expired",
            "D": "Restated",
            "E": "PendingReplace",
            "F": "Trade",
            "G": "TradeCorrect",
            "H": "TradeCancel",
            "I": "OrderStatus",
        },
    },
    151: {"name": "LeavesQty", "type": "QTY"},
    152: {"name": "CashOrderQty", "type": "QTY"},
    167: {"name": "SecurityType", "type": "STRING"},
    198: {"name": "SecondaryOrderID", "type": "STRING"},
    207: {"name": "SecurityExchange", "type": "EXCHANGE"},
    210: {"name": "MaxShow", "type": "QTY"},
    432: {"name": "ExpireDate", "type": "LOCALMKTDATE"},
    434: {
        "name": "CxlRejResponseTo",
        "type": "CHAR",
        "enum": {"1": "OrderCancelRequest", "2": "OrderCancelReplaceRequest"},
    },
    453: {"name": "NoPartyIDs", "type": "NUMINGROUP"},
}

MSG_TYPES: dict[str, str] = {
    "0": "Heartbeat",
    "1": "TestRequest",
    "2": "ResendRequest",
    "3": "Reject",
    "4": "SequenceReset",
    "5": "Logout",
    "6": "IndicationOfInterest",
    "7": "Advertisement",
    "8": "ExecutionReport",
    "9": "OrderCancelReject",
    "A": "Logon",
    "D": "NewOrderSingle",
    "E": "NewOrderList",
    "F": "OrderCancelRequest",
    "G": "OrderCancelReplaceRequest",
    "H": "OrderStatusRequest",
    "V": "MarketDataRequest",
    "W": "MarketDataSnapshotFullRefresh",
    "X": "MarketDataIncrementalRefresh",
    "j": "BusinessMessageReject",
}

FIELDS[35]["enum"] = dict(MSG_TYPES)

REQUIRED_FIELDS: dict[str, list[int]] = {
    "0": [],
    "1": [112],
    "2": [7, 16],
    "3": [45],
    "4": [36],
    "5": [],
    "A": [98, 108],
    "D": [11, 55, 54, 60, 40],
    "F": [41, 11, 55, 54, 60],
    "G": [41, 11, 55, 54, 60, 40],
    "8": [37, 17, 150, 39, 55, 54, 151, 14, 6],
    "9": [37, 11, 41, 39, 434],
}

ONE_OF_FIELDS: dict[str, list[list[int]]] = {
    "D": [[38, 152]],
    "G": [[38, 152]],
}

CONDITIONAL_FIELDS: dict[str, list[tuple[int, str, int]]] = {
    "D": [
        (40, "2", 44),
        (40, "4", 44),
        (40, "3", 99),
        (40, "4", 99),
    ],
    "G": [
        (40, "2", 44),
        (40, "4", 44),
        (40, "3", 99),
        (40, "4", 99),
    ],
}


def field_info(tag: int) -> dict | None:
    return FIELDS.get(tag)


def field_name(tag: int) -> str | None:
    entry = FIELDS.get(tag)
    return entry["name"] if entry else None


def enum_meaning(tag: int, value: str) -> str | None:
    entry = FIELDS.get(tag)
    if not entry:
        return None
    return entry.get("enum", {}).get(value)


def msg_type_name(value: str) -> str | None:
    return MSG_TYPES.get(value)


def tag_by_name(name: str) -> int | None:
    lowered = name.lower()
    for tag, entry in FIELDS.items():
        if entry["name"].lower() == lowered:
            return tag
    return None


def describe_tag(tag: int) -> dict:
    entry = FIELDS.get(tag)
    if not entry:
        return {"tag": tag, "known": False, "name": None, "type": None, "values": None}
    return {
        "tag": tag,
        "known": True,
        "name": entry["name"],
        "type": entry["type"],
        "is_header": tag in HEADER_TAGS,
        "is_trailer": tag in TRAILER_TAGS,
        "values": [
            {"value": value, "meaning": meaning}
            for value, meaning in entry.get("enum", {}).items()
        ] or None,
    }
