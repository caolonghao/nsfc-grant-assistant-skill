#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# ///
"""Generate references from a list of DOI, PMID, or arXiv identifiers using wenxian.

Examples:
    uv run scripts/generate_references.py refs.txt --format bibtex
    uv run scripts/generate_references.py refs.txt --format text --output references.txt
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def generate_citation(identifier: str, fmt: str) -> str | None:
    cmd = ["uvx", "wenxian", "from", identifier]
    if fmt != "bibtex":
        cmd.extend(["-t", fmt])

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=False)
    except subprocess.TimeoutExpired:
        print(f"Timeout for {identifier}", file=sys.stderr)
        return None

    if result.returncode == 0 and result.stdout.strip():
        return result.stdout.strip()

    print(f"Failed for {identifier}: {result.stderr.strip()}", file=sys.stderr)
    return None


def read_identifiers(path: Path) -> list[str]:
    return [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch generate references from identifiers")
    parser.add_argument("input", type=Path, help="File with one DOI, PMID, or arXiv ID per line")
    parser.add_argument(
        "--format",
        "-f",
        default="bibtex",
        choices=["bibtex", "text", "markdown"],
        help="Output format",
    )
    parser.add_argument("--output", "-o", type=Path, default=None, help="Output file")
    args = parser.parse_args()

    try:
        identifiers = read_identifiers(args.input)
    except OSError as exc:
        parser.error(f"cannot read input file {args.input}: {exc.strerror or exc}")
    except UnicodeError as exc:
        parser.error(f"cannot read input file {args.input}: {exc}")

    citations = []

    for index, identifier in enumerate(identifiers, start=1):
        print(f"[{index}/{len(identifiers)}] Processing {identifier}", file=sys.stderr)
        citation = generate_citation(identifier, args.format)
        if citation:
            citations.append(citation)

    output = "\n\n".join(citations)
    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")
        print(f"Wrote {len(citations)}/{len(identifiers)} citations to {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
