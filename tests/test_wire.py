import pytest

from fix_protocol_mcp import dictionary
from fix_protocol_mcp.wire import (
    FixParseError,
    compute_body_length,
    compute_checksum,
    detect_delimiter,
    split_fields,
)

SOH = dictionary.SOH

LOGON = "8=FIX.4.2|9=65|35=A|49=SERVER|56=CLIENT|34=177|52=20090107-18:15:16|98=0|108=30|10=062|"


def test_split_fields_pipe():
    fields = split_fields(LOGON)
    assert fields[0] == (8, "FIX.4.2")
    assert fields[2] == (35, "A")
    assert fields[-1] == (10, "062")


def test_split_fields_soh_and_caret_equivalent():
    soh_form = LOGON.replace("|", SOH)
    caret_form = LOGON.replace("|", "^")
    assert split_fields(soh_form) == split_fields(caret_form) == split_fields(LOGON)


def test_detect_delimiter():
    assert detect_delimiter(LOGON) == "|"
    assert detect_delimiter(LOGON.replace("|", SOH)) == SOH


@pytest.mark.parametrize("bad", ["", "   ", "no-delimiter-here", "8=FIX|abc|10=1|", "8=FIX|xx=2|10=1|"])
def test_split_fields_rejects_malformed(bad):
    with pytest.raises(FixParseError):
        split_fields(bad)


def test_body_length_matches_known_vector():
    assert compute_body_length(split_fields(LOGON)) == 65


def test_checksum_matches_known_vector():
    assert compute_checksum(split_fields(LOGON)) == "062"


def test_checksum_is_three_digits():
    fields = split_fields("8=A|9=1|35=0|")
    assert len(compute_checksum(fields)) == 3
