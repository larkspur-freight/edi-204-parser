# edi-204-parser

A small Python library that reads X12 204 motor carrier load tenders and returns plain objects. Larkspur Freight Co. uses it to take tenders from customers, and publishes it under the MIT license because the format is the same for every carrier.

It has no dependencies and runs on Python 3.11 and 3.12.

## Install

```
pip install git+https://github.com/larkspur-freight/edi-204-parser
```

This installs the package `edi204-parser`, which you import as `edi204`.
