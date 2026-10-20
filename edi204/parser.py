"""Parse X12 204 motor carrier load tenders into plain Python objects."""
from dataclasses import dataclass, field
from typing import Dict, List

KG_TO_LB = 2.20462


class EdiError(ValueError):
    """Raised when a tender cannot be read."""


@dataclass
class Stop:
    sequence: int
    reason: str
    name: str = ""
    city: str = ""
    state: str = ""


@dataclass
class Tender:
    sender: str
    receiver: str
    group_control: str
    load_id: str = ""
    references: Dict[str, str] = field(default_factory=dict)
    weight_lb: float = 0.0
    stops: List[Stop] = field(default_factory=list)


def split_segments(text):
    """Return the element separator and the segments of one interchange."""
    if not text.startswith("ISA") or len(text) < 106:
        raise EdiError("ISA segment is missing or shorter than 106 characters")
    separator = text[3]
    terminator = text[105]
    segments = [raw.strip() for raw in text.split(terminator)]
    return separator, [s for s in segments if s]


def _el(elements, index):
    return elements[index].strip() if index < len(elements) else ""


def _int(value):
    try:
        return int(value or 0)
    except ValueError:
        raise EdiError("expected a number, got %r" % value) from None


def parse(text):
    """Parse one 204 interchange into a Tender."""
    separator, segments = split_segments(text)
    tender = None
    stop = None
    first = 0
    for position, segment in enumerate(segments):
        el = segment.split(separator)
        tag = el[0]
        if tag == "GS":
            tender = Tender(sender=_el(el, 2), receiver=_el(el, 3), group_control=_el(el, 6))
        elif tender is None:
            continue
        elif tag == "ST":
            first = position
        elif tag == "SE" and _int(_el(el, 1)) != position - first + 1:
            raise EdiError("SE count does not match the segments from ST to SE")
        elif tag == "B2":
            tender.load_id = _el(el, 4)
        elif tag == "L11" and _el(el, 2):
            tender.references[_el(el, 2)] = _el(el, 1)
        elif tag == "AT8":
            weight = float(_el(el, 3) or 0)
            if _el(el, 2) == "K":
                weight *= KG_TO_LB
            tender.weight_lb = round(weight, 1)
        elif tag == "S5":
            stop = Stop(sequence=_int(_el(el, 1)), reason=_el(el, 2))
            tender.stops.append(stop)
        elif tag == "N1" and stop is not None:
            stop.name = _el(el, 2)
        elif tag == "N4" and stop is not None:
            stop.city = _el(el, 1)
            stop.state = _el(el, 2)
    if tender is None:
        raise EdiError("no GS segment in the interchange")
    return tender


def _check_isa(text):
    """Refuse an ISA segment whose element separator or terminator cannot be one."""
    if not text.startswith("ISA") or len(text) < 106:
        return  # split_segments reports a missing or short ISA
    separator, terminator = text[3], text[105]
    for character in (separator, terminator):
        if character.isalnum() or character.isspace():
            raise EdiError("ISA segment declares %r as a separator" % character)
    if separator == terminator:
        raise EdiError("ISA segment uses one character as separator and terminator")


# The reader below is the 1.3.0 code, untouched on purpose: valid tenders read exactly as before.
_read_tender = parse


def parse(text):
    """Parse one 204 interchange into a Tender.

    Anything wrong with the input raises EdiError, never another exception type.
    """
    _check_isa(text)
    try:
        tender = _read_tender(text)
    except EdiError:
        raise
    except (ValueError, IndexError) as error:
        raise EdiError("malformed tender: %s" % error) from error
    # NaN is the only value that is not equal to itself
    if tender.weight_lb != tender.weight_lb or abs(tender.weight_lb) == float("inf"):
        raise EdiError("the AT8 weight is not a finite number")
    return tender
