# Contributing

Thank you for looking at the parser. It is small on purpose.

## Never paste a real tender

Replace every name, address, phone number and reference number before a tender goes into an issue, a test or a pull request. Keep the separators and the segment layout exactly as they were. Any tender file you add to the tests must be made up.

If you cannot remove what identifies the sender and the receiver, do not send the file. Describe the segment layout in words and we will build one.

## Before you start

Open an issue first for anything that changes what `parse` returns or adds a field to `Tender`. Fixes with a test are welcome as pull requests from a fork.

## Run the tests

```sh
pip install -e . pytest ruff
ruff check .
pytest
```

CI runs the same on Python 3.11 and 3.12. A pull request needs both green.

## Write a test

`tests/test_parser.py` has `tender_text()`, which builds a whole interchange from an ISA segment, a GS segment and the 12 segments from ST to SE. Change one piece and parse it. The SE count is the number of segments from ST to SE inclusive, so if you add a segment, change the count.

## Pull requests

One change per pull request, with a test. Releases follow semantic versioning and are published by a maintainer.
