import pytest

from edi204 import EdiError, parse


def isa(control="000000417"):
    fields = [
        "ISA", "00", " " * 10, "00", " " * 10, "ZZ", "DELMARPROD".ljust(15),
        "ZZ", "LKSP".ljust(15), "260421", "0815", "U", "00401", control, "0", "P", ">",
    ]
    return "*".join(fields) + "~"


GS = "GS*SM*DELMARPROD*LKSP*260421*0815*417*X*004010~"


def tender_text(gs=GS, weight="AT8*G*L*8450*14~", glue=""):
    segments = [
        isa(), gs, "ST*204*0001~", "B2**LKSP**SHP-204417**PP~",
        "L11*BOL-5170*BM~", "L11*PO-31877*PO~", weight,
        "S5*1*LD~", "N1*SH*Delmar Produce Cooperative~", "N4*Fresno*CA*93706~",
        "S5*2*UL~", "N1*CN*Truckee Meadows Receiving~", "N4*Reno*NV*89502~",
        "SE*12*0001~", "GE*1*417~", "IEA*1*000000417~",
    ]
    return glue.join(segments)


def test_se_count_matches_the_segments_from_st_to_se():
    segments = tender_text().split("~")
    start = next(i for i, s in enumerate(segments) if s.startswith("ST*"))
    end = next(i for i, s in enumerate(segments) if s.startswith("SE*"))
    assert int(segments[end].split("*")[1]) == end - start + 1


def test_envelope_fields():
    tender = parse(tender_text())
    assert tender.sender == "DELMARPROD"
    assert tender.receiver == "LKSP"
    assert tender.group_control == "417"
    assert tender.load_id == "SHP-204417"


def test_references_are_keyed_by_qualifier():
    tender = parse(tender_text())
    assert tender.references == {"BM": "BOL-5170", "PO": "PO-31877"}


def test_stops_carry_name_and_city():
    stops = parse(tender_text()).stops
    assert [(s.sequence, s.reason, s.city, s.state) for s in stops] == [
        (1, "LD", "Fresno", "CA"),
        (2, "UL", "Reno", "NV"),
    ]
    assert stops[0].name == "Delmar Produce Cooperative"


@pytest.mark.parametrize("n3", ["N3*1200 Example Way~", "N3*1200 Example Way*Door 7~"])
def test_stop_address_comes_from_the_first_n3_element(n3):
    text = tender_text().replace(
        "N1*CN*Truckee Meadows Receiving~",
        "N1*CN*Receiving Dock~" + n3,
    ).replace("SE*12*", "SE*13*")
    pickup, delivery = parse(text).stops
    assert pickup.address == ""
    assert delivery.address == "1200 Example Way"
    assert (delivery.name, delivery.city, delivery.state) == ("Receiving Dock", "Reno", "NV")


def test_stop_address_does_not_carry_over_to_the_next_stop():
    text = tender_text().replace("N4*Fresno", "N3*42 Sample Road~N4*Fresno")
    text = text.replace("SE*12*", "SE*13*")
    assert [stop.address for stop in parse(text).stops] == ["42 Sample Road", ""]


def test_missing_gs_raises():
    text = tender_text().replace(GS, "")
    with pytest.raises(EdiError):
        parse(text)


def test_blank_gs_segment_parses():
    tender = parse(tender_text(gs="GS" + "*" * 8 + "~"))
    assert tender.load_id == "SHP-204417"


def test_short_isa_raises():
    with pytest.raises(EdiError):
        parse("ISA*00*too short~")


def test_bare_gs_segment_gives_empty_group():
    tender = parse(tender_text(gs="GS~"))
    assert (tender.sender, tender.receiver, tender.group_control) == ("", "", "")
    assert tender.references["BM"] == "BOL-5170"
    assert len(tender.stops) == 2


def test_pounds_pass_through():
    tender = parse(tender_text(weight="AT8*G*L*8450*14~"))
    assert tender.weight_lb == 8450.0


def test_kilograms_convert_to_pounds():
    tender = parse(tender_text(weight="AT8*G*K*3200*14~"))
    assert tender.weight_lb == 7054.8


def test_line_breaks_after_terminator_are_ignored():
    tender = parse(tender_text(glue="\n"))
    assert tender.load_id == "SHP-204417"
    assert len(tender.stops) == 2


def test_pounds_with_a_decimal_are_kept():
    tender = parse(tender_text(weight="AT8*G*L*8450.5*14~"))
    assert tender.weight_lb == 8450.5



def test_kilograms_with_a_decimal_are_converted_and_rounded():
    tender = parse(tender_text(weight="AT8*G*K*1450.5*14~"))
    # 1450.5 x 2.20462 = 3197.8013, which rounds to 3197.8
    assert tender.weight_lb == 3197.8


@pytest.mark.parametrize("weight", ["84x0", "8,450"])
def test_a_weight_that_is_not_a_number_raises_edierror(weight):
    with pytest.raises(EdiError):
        parse(tender_text(weight="AT8*G*L*%s*14~" % weight))


@pytest.mark.parametrize("weight", ["nan", "inf", "-inf"])
def test_a_weight_that_is_not_finite_raises_edierror(weight):
    with pytest.raises(EdiError):
        parse(tender_text(weight="AT8*G*L*%s*14~" % weight))


def test_an_element_separator_that_is_a_letter_is_refused():
    with pytest.raises(EdiError):
        parse(tender_text().replace("*", "A"))


def test_a_terminator_that_is_a_digit_is_refused():
    with pytest.raises(EdiError):
        parse(tender_text().replace("~", "7"))


def test_a_terminator_that_equals_the_separator_is_refused():
    with pytest.raises(EdiError):
        parse(tender_text().replace("~", "*"))
