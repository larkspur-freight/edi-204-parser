from pathlib import Path

import pytest

from edi204 import EdiError
from edi204.batch import parse_all

DATA = Path(__file__).resolve().parent / "data"


def two_sets():
    one = (DATA / "two-stops.edi").read_text().strip()
    other = (DATA / "three-stops.edi").read_text().strip()
    second_set = other[other.index("ST*204") : other.index("GE*")]
    return one.replace("GE*1*512~", second_set + "GE*2*512~")


def test_each_transaction_set_becomes_its_own_tender():
    tenders = parse_all(two_sets())
    assert [t.load_id for t in tenders] == ["SHP-204512", "SHP-204513"]
    assert [len(t.stops) for t in tenders] == [2, 3]


def test_no_transaction_set_is_an_error():
    with pytest.raises(EdiError):
        parse_all("ISA*00*" + " " * 10 + "*" * 3)
