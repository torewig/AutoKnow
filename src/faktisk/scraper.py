"""Collect fact-check articles from faktisk.no.

The site renders article metadata in HTML plus JSON-LD `ClaimReview`
blocks; we try JSON-LD first (richer and more stable) and fall back to
HTML selectors. The scraper is polite: one request per ~1s, respects
robots.txt, identifies itself in the User-Agent.

Run via `scripts/run_scrape.py`.
"""

from __future__ import annotations

import json
import logging
import re
import time
from dataclasses import asdict, dataclass
from typing import Iterator
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

log = logging.getLogger(__name__)

BASE_URL = "https://www.faktisk.no"
LISTING_URL = f"{BASE_URL}/faktasjekker"
USER_AGENT = (
    "AutoKnow/0.1 (research; computational text analysis; "
    "contact via github.com/torewig/autoknow)"
)
REQUEST_DELAY_S = 1.0


@dataclass
class Article:
    url: str
    title: str
    claim: str
    target: str
    verdict_raw: str
    published: str | None
    body: str

    def to_dict(self) -> dict:
        return asdict(self)


class Scraper:
    def __init__(self, session: requests.Session | None = None, delay: float = REQUEST_DELAY_S):
        self.session = session or requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT})
        self.delay = delay
        self._robots = self._load_robots()

    def _load_robots(self) -> RobotFileParser:
        rp = RobotFileParser()
        rp.set_url(urljoin(BASE_URL, "/robots.txt"))
        try:
            rp.read()
        except Exception as e:  # network down, unreachable, etc.
            log.warning("Could not read robots.txt: %s — assuming allowed.", e)
        return rp

    def _allowed(self, url: str) -> bool:
        try:
            return self._robots.can_fetch(USER_AGENT, url)
        except Exception:
            return True

    def _get(self, url: str) -> str:
        if not self._allowed(url):
            raise PermissionError(f"Disallowed by robots.txt: {url}")
        log.debug("GET %s", url)
        time.sleep(self.delay)
        r = self.session.get(url, timeout=20)
        r.raise_for_status()
        return r.text

    # --------------------------------------------------------------
    # Listing
    # --------------------------------------------------------------
    def iter_article_urls(self, max_pages: int = 20) -> Iterator[str]:
        seen: set[str] = set()
        for page in range(1, max_pages + 1):
            url = LISTING_URL if page == 1 else f"{LISTING_URL}?page={page}"
            try:
                html = self._get(url)
            except requests.HTTPError as e:
                log.info("Listing stopped at page %d (%s).", page, e)
                return
            soup = BeautifulSoup(html, "lxml")
            new_on_page = 0
            for a in soup.select("a[href]"):
                href = a["href"]
                if not isinstance(href, str):
                    continue
                if "/faktasjekker/" not in href:
                    continue
                full = urljoin(BASE_URL, href).split("#", 1)[0].split("?", 1)[0]
                if full.rstrip("/") in {LISTING_URL.rstrip("/")}:
                    continue
                if full in seen:
                    continue
                seen.add(full)
                new_on_page += 1
                yield full
            if new_on_page == 0:
                log.info("No new articles on page %d; stopping.", page)
                return

    # --------------------------------------------------------------
    # Article
    # --------------------------------------------------------------
    def fetch_article(self, url: str) -> Article | None:
        html = self._get(url)
        soup = BeautifulSoup(html, "lxml")

        data = self._extract_claim_review(soup)
        title = (
            data.get("title")
            or (soup.title.get_text(strip=True) if soup.title else "")
            or ""
        )
        claim = data.get("claim") or self._first_text(soup, ".claim, [class*=claim]")
        target = data.get("target") or self._first_text(soup, ".author, [class*=author], [class*=kilde]")
        verdict_raw = data.get("verdict") or self._first_text(
            soup, ".verdict, [class*=verdict], [class*=dom]"
        )
        published = data.get("published")
        body = self._article_body(soup)

        if not (claim or verdict_raw):
            log.debug("Skipping %s — no claim/verdict detected.", url)
            return None

        return Article(
            url=url,
            title=title,
            claim=claim or "",
            target=target or "",
            verdict_raw=verdict_raw or "",
            published=published,
            body=body,
        )

    @staticmethod
    def _extract_claim_review(soup: BeautifulSoup) -> dict:
        """Parse schema.org ClaimReview JSON-LD, if present."""
        out: dict = {}
        for tag in soup.find_all("script", type="application/ld+json"):
            try:
                payload = json.loads(tag.string or "")
            except (json.JSONDecodeError, TypeError):
                continue
            candidates = payload if isinstance(payload, list) else [payload]
            for item in candidates:
                if not isinstance(item, dict):
                    continue
                t = item.get("@type")
                if t == "ClaimReview" or (isinstance(t, list) and "ClaimReview" in t):
                    claim_reviewed = item.get("claimReviewed") or ""
                    rating = item.get("reviewRating") or {}
                    author_of_claim = (item.get("itemReviewed") or {}).get("author") or {}
                    target_name = (
                        author_of_claim.get("name")
                        if isinstance(author_of_claim, dict)
                        else ""
                    ) or ""
                    out["claim"] = claim_reviewed
                    out["verdict"] = (
                        rating.get("alternateName")
                        or rating.get("name")
                        or ""
                    )
                    out["target"] = target_name
                    out["title"] = item.get("headline") or ""
                    out["published"] = item.get("datePublished")
                    return out
        return out

    @staticmethod
    def _first_text(soup: BeautifulSoup, selector: str) -> str:
        el = soup.select_one(selector)
        return el.get_text(" ", strip=True) if el else ""

    @staticmethod
    def _article_body(soup: BeautifulSoup) -> str:
        article = soup.find("article") or soup.find("main") or soup
        text = article.get_text(" ", strip=True)
        return re.sub(r"\s+", " ", text)
