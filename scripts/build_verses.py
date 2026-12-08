#!/usr/bin/env python3
"""Download the official Berean Standard Bible text and build ``verses.tsv``.

Source: the BSB verse-by-verse text file published by the Berean Bible
Translation Committee at https://bereanbible.com/bsb.txt
The BSB text was dedicated to the public domain on 30 April 2023
(see https://berean.bible/licensing.htm).

The output file is tab-separated ``reference<TAB>text`` lines in Bible
order, with whitespace normalised.  Verses that have no text in the
source (16 in the current release) are omitted.  Duplicate-text and
mid-sentence fragment filtering happens at load time in
``custom_components/daily_bible_verse/verses.py`` so the bundled data
stays a faithful copy of the source text.

Usage:
    python3 scripts/build_verses.py [--output PATH] [--source-url URL]
"""

from __future__ import annotations

import argparse
import ssl
import sys
import urllib.request
from pathlib import Path

DEFAULT_SOURCE_URL = "https://bereanbible.com/bsb.txt"
REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT = REPO_ROOT / "custom_components" / "daily_bible_verse" / "verses.tsv"


def parse_source(raw: bytes) -> list[tuple[str, str]]:
    """Parse the BSB ``bsb.txt`` download into (reference, text) pairs."""
    lines = raw.decode("utf-8-sig").splitlines()
    # Skip the title/licence lines and the "Verse\tBerean Standard Bible"
    # header line.
    try:
        header_index = next(
            i for i, line in enumerate(lines) if line.startswith("Verse\t")
        )
    except StopIteration as exc:
        raise ValueError("Could not find the verse header in the source file") from exc

    verses: list[tuple[str, str]] = []
    for line in lines[header_index + 1 :]:
        reference, separator, text = line.partition("\t")
        if not separator:
            continue
        reference = reference.strip()
        text = " ".join(text.split())
        if not reference or not text:
            # A handful of verses are blank in the official text file.
            continue
        verses.append((reference, text))
    return verses


def _ssl_context() -> ssl.SSLContext:
    """Default TLS context, using certifi's bundle when available (macOS)."""
    try:
        import certifi  # type: ignore[import-not-found]
    except ImportError:
        return ssl.create_default_context()
    return ssl.create_default_context(cafile=certifi.where())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--source-url", default=DEFAULT_SOURCE_URL)
    parser.add_argument(
        "--input-file",
        type=Path,
        default=None,
        help="Parse this local bsb.txt instead of downloading it.",
    )
    args = parser.parse_args(argv)

    if args.input_file is not None:
        print(f"Reading BSB text from {args.input_file} ...")
        raw = args.input_file.read_bytes()
    else:
        print(f"Downloading BSB text from {args.source_url} ...")
        with urllib.request.urlopen(
            args.source_url, timeout=60, context=_ssl_context()
        ) as response:
            raw = response.read()

    verses = parse_source(raw)
    if not verses:
        print(
            "No verses found in the downloaded file; refusing to write.",
            file=sys.stderr,
        )
        return 1

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        "".join(f"{reference}\t{text}\n" for reference, text in verses),
        encoding="utf-8",
    )
    print(f"Wrote {len(verses)} verses to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
