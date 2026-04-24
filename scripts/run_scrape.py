"""Scrape faktisk.no and write raw articles to JSON.

Needs network access to https://www.faktisk.no/.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

# Allow `python scripts/run_scrape.py` without installing the package.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from faktisk.scraper import Scraper  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="Scrape faktisk.no fact-check articles.")
    ap.add_argument("--out", type=Path, required=True, help="Output JSON file.")
    ap.add_argument("--max-pages", type=int, default=20, help="Listing pages to walk.")
    ap.add_argument("--limit", type=int, default=None, help="Cap number of articles.")
    ap.add_argument("--delay", type=float, default=1.0, help="Seconds between requests.")
    ap.add_argument("-v", "--verbose", action="count", default=0)
    args = ap.parse_args()

    logging.basicConfig(
        level=logging.WARNING - 10 * min(args.verbose, 2),
        format="%(asctime)s %(levelname)s %(message)s",
    )

    scraper = Scraper(delay=args.delay)
    out: list[dict] = []
    for i, url in enumerate(scraper.iter_article_urls(max_pages=args.max_pages)):
        if args.limit is not None and i >= args.limit:
            break
        try:
            article = scraper.fetch_article(url)
        except Exception as e:
            logging.warning("Failed to fetch %s: %s", url, e)
            continue
        if article is None:
            continue
        out.append(article.to_dict())
        if (i + 1) % 10 == 0:
            print(f"Scraped {i + 1} articles", file=sys.stderr)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(out)} articles → {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
