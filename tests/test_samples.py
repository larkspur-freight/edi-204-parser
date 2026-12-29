from pathlib import Path

from edi204 import parse

DATA = Path(__file__).resolve().parent / "data"


def read(name):
    return parse((DATA / name).read_text())


def stops(tender):
    return [(s.sequence, s.reason, s.city, s.state) for s in tender.stops]


def test_two_stop_sample():
    tender = read("two-stops.edi")
    assert (tender.sender, tender.receiver, tender.group_control) == ("SHIPPERCO", "LKSP", "512")
    assert tender.load_id == "SHP-204512"
    assert tender.references == {"BM": "BOL-5233", "PO": "PO-33012"}
    assert tender.weight_lb == 6120.0
    assert stops(tender) == [(1, "LD", "Stockton", "CA"), (2, "UL", "Reno", "NV")]


def test_two_stop_sample_with_n9_purchase_order():
    text = (DATA / "two-stops.edi").read_text()
    text = text.replace("L11*PO-33012*PO~", "N9*PO*PO-90210~")
    assert parse(text).references == {"BM": "BOL-5233", "PO": "PO-90210"}


def test_three_stop_sample_keeps_the_order_of_the_stops():
    tender = read("three-stops.edi")
    assert tender.load_id == "SHP-204513"
    assert stops(tender) == [
        (1, "LD", "Stockton", "CA"),
        (2, "UL", "Sacramento", "CA"),
        (3, "UL", "Reno", "NV"),
    ]
    assert tender.stops[1].name == "Example Receiving Dock"


def test_sample_with_a_blank_group_header_still_has_its_load():
    tender = read("blank-gs.edi")
    assert (tender.sender, tender.receiver, tender.group_control) == ("", "", "")
    assert tender.load_id == "SHP-204514"
    assert tender.weight_lb == 2210.0
    assert stops(tender)[1] == (2, "UL", "Carson City", "NV")
