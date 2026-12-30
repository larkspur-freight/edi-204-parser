"""Read an interchange that holds several transaction sets."""
from .parser import EdiError, parse, split_segments


def parse_all(text):
    """Return one Tender for each ST ... SE transaction set in the interchange."""
    separator, segments = split_segments(text)
    terminator = text[105]
    header, sets, current = [], [], None
    for segment in segments:
        tag = segment.split(separator)[0]
        if tag == "ST":
            current = [segment]
        elif tag == "SE" and current is not None:
            current.append(segment)
            sets.append(current)
            current = None
        elif current is not None:
            current.append(segment)
        elif not sets:
            header.append(segment)
    if not sets:
        raise EdiError("no ST ... SE transaction set in the interchange")
    return [parse(terminator.join(header + one) + terminator) for one in sets]
