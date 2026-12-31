"""python -m edi204 FILE: print the tender in a file as JSON."""
import dataclasses
import json
import sys

from . import EdiError, parse


def main(argv):
    if len(argv) != 2:
        print("usage: python -m edi204 FILE", file=sys.stderr)
        return 2
    try:
        with open(argv[1]) as handle:
            tender = parse(handle.read())
    except (OSError, EdiError) as error:
        print("error: %s" % error, file=sys.stderr)
        return 1
    print(json.dumps(dataclasses.asdict(tender), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
