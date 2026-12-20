"""The markdown report table (issue #1)."""

from curvecheck import report
from curvecheck.cli import main

CURVES = ("P-256", "P-384", "P-521", "secp256k1", "Curve25519", "Ed25519")


def test_markdown_table_has_a_header_and_a_row_per_curve() -> None:
    table = report.build().markdown_table()
    lines = table.splitlines()

    assert lines[0].startswith("| curve |")
    assert lines[1].startswith("| --- |")
    assert len(lines) == 2 + len(CURVES)
    for name in CURVES:
        assert f"| {name} |" in table


def test_cli_prints_the_markdown_table(capsys) -> None:
    assert main(["report", "--format", "markdown"]) == 0

    output = capsys.readouterr().out
    assert output.startswith("| curve |")
    for name in CURVES:
        assert f"| {name} |" in output
