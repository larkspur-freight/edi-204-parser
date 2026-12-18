import json
from pathlib import Path

from edi204 import __main__ as cli

DATA = Path(__file__).resolve().parent / "data"


def test_prints_the_tender_as_json(capsys):
    assert cli.main(["edi204", str(DATA / "two-stops.edi")]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["load_id"] == "SHP-204512"
    assert result["weight_lb"] == 6120.0
    assert [stop["city"] for stop in result["stops"]] == ["Stockton", "Reno"]


def test_a_file_that_is_not_a_tender_is_an_error(tmp_path, capsys):
    path = tmp_path / "bad.edi"
    path.write_text("not a tender")
    assert cli.main(["edi204", str(path)]) == 1
    assert "ISA segment" in capsys.readouterr().err


def test_no_file_prints_usage(capsys):
    assert cli.main(["edi204"]) == 2
    assert "usage" in capsys.readouterr().err
