"""What the README says must be what the code does.

The table is the report's own Markdown table, the console blocks are real output,
the command list is the CLI's command list, and the counts are counted.
"""

from __future__ import annotations

import contextlib
import io
import re
import shlex
from pathlib import Path

from curvecheck import report, selftest
from curvecheck.cli import build_parser, main

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")


def _run(argv: list[str]) -> tuple[int, str]:
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        code = main(argv)
    return code, buffer.getvalue()


def _console_blocks() -> list[tuple[list[str], str]]:
    """Each ```console block: the command after `$ curvecheck`, and what follows it."""
    blocks = []
    for body in re.findall(r"```console\n(.*?)```", README, flags=re.S):
        first, _, rest = body.partition("\n")
        assert first.startswith("$ curvecheck "), first
        blocks.append((shlex.split(first.removeprefix("$ curvecheck ")), rest))
    return blocks


def _markdown_table() -> str:
    """The report's summary table as Markdown, failures in bold, as the README shows it."""
    built = report.build()
    rows = [line.split() for line in built.summary_table().splitlines()]
    header, body = rows[0], rows[2:]
    lines = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    for row in body:
        cells = [row[0], *(f"**{cell}**" if cell == "FAIL" else cell for cell in row[1:])]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def test_the_summary_table_is_the_reports_own() -> None:
    match = re.search(
        r"<!-- generated from the report's summary table[^>]*-->\n(.*?)\n<!-- end generated -->", README, re.S
    )
    assert match, "the generated table markers are missing"
    assert match.group(1) == _markdown_table()


def test_console_blocks_are_real_output() -> None:
    blocks = _console_blocks()
    assert len(blocks) >= 2
    for argv, expected in blocks:
        code, out = _run(argv)
        assert code == 0, argv
        assert out == expected, argv


def test_every_listed_command_exists_and_runs() -> None:
    listed = re.findall(r"^curvecheck ([a-z]+)(.*?)\s+#", README, flags=re.M)
    assert listed
    commands = {name for name, _ in listed}
    parser = build_parser()
    subparsers = next(action for action in parser._actions if action.dest == "command")
    assert commands == set(subparsers.choices), "README lists a different set of commands from the CLI"
    for name, rest in listed:
        code, out = _run([name, *shlex.split(rest)])
        assert code == 0 and out.strip(), name


def test_the_selftest_count_is_counted() -> None:
    count = len(selftest.run())
    assert f"checks {count} published answers" in README
    assert f"selftest-{count}%20published%20answers" in README


def test_the_dependency_claim_holds() -> None:
    lines = sum(
        len((ROOT / "src" / "curvecheck" / name).read_text(encoding="utf-8").splitlines())
        for name in ("field.py", "points.py")
    )
    assert lines < 400
    assert "two modules of under 400 lines" in README
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert "dependencies = []" in pyproject


def test_the_install_line_does_not_promise_pypi() -> None:
    assert "pip install curvecheck\n" not in README
    assert 'pip install "git+https://github.com/simomistralii/curvecheck"' in README


def test_relative_links_resolve() -> None:
    for target in re.findall(r"\]\(((?:docs|CONTRIBUTING|LICENSE)[^)#]*)\)", README):
        assert (ROOT / target).exists(), target
    for target in re.findall(r'src="(docs/[^"]+)"', README):
        assert (ROOT / target).exists(), target
