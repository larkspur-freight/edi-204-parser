# edi-204-parser

A small Python library that reads X12 204 motor carrier load tenders and returns plain objects. Larkspur Freight Co. uses it to take tenders from customers, and publishes it under the MIT license because the format is the same for every carrier.

It has no dependencies and runs on Python 3.11 and 3.12.

## Install

```
pip install git+https://github.com/larkspur-freight/edi-204-parser@v1.3.1
```

This installs the package `edi204-parser`, which you import as `edi204`.

## Usage

```python
from edi204 import parse

with open("tender.edi") as handle:
    tender = parse(handle.read())

print(tender.load_id)        # SHP-204417
print(tender.weight_lb)      # 8450.0
print(tender.references)     # {"BM": "BOL-5170", "PO": "PO-31877"}

for stop in tender.stops:
    print(stop.sequence, stop.reason, stop.name, stop.address, stop.city, stop.state)
```

## What it reads

| Segment | Result |
|---|---|
| GS | `sender`, `receiver`, `group_control` (empty strings when the segment is blank) |
| B2 | `load_id` |
| L11 | `references`, keyed by qualifier |
| AT8 | `weight_lb` |
| S5, N1, N3, N4 | `stops`, each with reason, name, address (first N3 element, empty if absent), city and state |

Anything else is skipped. A file with no GS segment, or an ISA segment shorter than 106 characters in total, raises `EdiError`. `EdiError` is the only exception `parse` is meant to raise on a file it cannot read.

## Tests

```
pip install pytest
pytest
```

## Contributing

Open an issue first for anything that changes what `parse` returns. Fixes with a test are welcome from forks. Releases follow semantic versioning; the changes for each one are on the Releases page.

## Separators and line breaks

`parse` reads the element separator and segment terminator from the ISA segment, so files that use `*` and `~` and files that use other characters both work. Line breaks after a terminator are ignored.

## Weights

AT8 weights sent in kilograms (unit K) are converted to pounds and rounded to one decimal. Weights in pounds (unit L) are returned as sent.

## Which release to use

1.3.1 replaces 1.3.0 for anyone who parses tenders from senders they do not control: malformed input now always raises `EdiError`, as this page says. The install line above is pinned to `@v1.3.1`.
