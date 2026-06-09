#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# ///
"""Search academic literature using the OpenAlex API.

Examples:
    uv run scripts/search_literature.py "energy saving equipment renewal performance indicators" --limit 20
    uv run scripts/search_literature.py "digital public service infrastructure evaluation" --year-from 2022 --sort publication_date --compact
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request


OPENALEX_API = "https://api.openalex.org/works"
MAILTO = "ndrc-bid-assistant@example.com"


def result_limit(value: str) -> int:
    try:
        limit = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be an integer from 1 to 50") from exc
    if not 1 <= limit <= 50:
        raise argparse.ArgumentTypeError("must be an integer from 1 to 50")
    return limit


def reconstruct_abstract(index: dict[str, list[int]] | None) -> str:
    if not index:
        return ""

    positions: list[tuple[int, str]] = []
    for word, word_positions in index.items():
        for pos in word_positions:
            positions.append((pos, word))

    return " ".join(word for _, word in sorted(positions))


def search(
    query: str,
    limit: int = 10,
    year_from: int | None = None,
    sort: str = "relevance_score",
) -> list[dict]:
    params = {
        "search": query,
        "per_page": min(limit, 50),
        "mailto": MAILTO,
    }

    if sort != "relevance_score":
        params["sort"] = f"{sort}:desc"

    if year_from:
        params["filter"] = f"from_publication_date:{year_from}-01-01"

    url = f"{OPENALEX_API}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"Accept": "application/json"})

    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))

    results = []
    for work in payload.get("results", []):
        authors = [
            authorship.get("author", {}).get("display_name", "")
            for authorship in work.get("authorships", [])
        ]

        doi = work.get("doi", "") or ""
        if doi.startswith("https://doi.org/"):
            doi = doi.removeprefix("https://doi.org/")

        source = (work.get("primary_location") or {}).get("source") or {}
        abstract = reconstruct_abstract(work.get("abstract_inverted_index"))

        results.append(
            {
                "title": work.get("title", ""),
                "doi": doi,
                "authors": authors[:8],
                "year": work.get("publication_year"),
                "journal": source.get("display_name", ""),
                "cited_by_count": work.get("cited_by_count", 0),
                "openalex_id": work.get("id", ""),
                "abstract": abstract[:800],
            }
        )

    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Search academic literature via OpenAlex")
    parser.add_argument("query", help="Search query")
    parser.add_argument("--limit", type=result_limit, default=10, help="Number of results, 1-50")
    parser.add_argument("--year-from", type=int, default=None, help="Filter papers from this year")
    parser.add_argument(
        "--sort",
        default="relevance_score",
        choices=["relevance_score", "cited_by_count", "publication_date"],
        help="Sort order",
    )
    parser.add_argument("--compact", action="store_true", help="Print one line per paper")
    args = parser.parse_args()

    try:
        results = search(args.query, args.limit, args.year_from, args.sort)
    except urllib.error.HTTPError as exc:
        print(f"OpenAlex request failed: HTTP {exc.code} {exc.reason}", file=sys.stderr)
        raise SystemExit(1) from None
    except urllib.error.URLError as exc:
        print(f"OpenAlex request failed: {exc.reason}", file=sys.stderr)
        raise SystemExit(1) from None
    except TimeoutError:
        print("OpenAlex request timed out", file=sys.stderr)
        raise SystemExit(1) from None

    if args.compact:
        for paper in results:
            authors = ", ".join(paper["authors"][:3])
            if len(paper["authors"]) > 3:
                authors += " et al."
            print(
                f"[{paper['year']}] {paper['title']} | {authors} | "
                f"{paper['journal']} | DOI:{paper['doi']} | Cited:{paper['cited_by_count']}"
            )
    else:
        print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
