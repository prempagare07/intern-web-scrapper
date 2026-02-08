"""
LinkedIn-specific scraper for finding hiring manager posts and job listings.
Uses web scraping since LinkedIn API requires special partnership access.
"""

import logging
import re
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import quote_plus

import requests
from bs4 import BeautifulSoup

from config import Config

logger = logging.getLogger(__name__)


class LinkedInPostScraper:
    """Scrapes LinkedIn posts from hiring managers via search engines."""

    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }

    # Hiring intent phrases to detect in post content
    HIRING_SIGNALS = [
        "i'm hiring", "i am hiring", "we're hiring", "we are hiring",
        "hiring a", "looking for a", "looking to hire",
        "join my team", "join our team",
        "dm me", "send me your resume", "email me",
        "open position", "open role", "new opening",
        "excited to announce", "growing the team", "expanding our team",
    ]

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)

    def search_linkedin_posts(self, role, location="USA", max_results=20):
        """Search for LinkedIn posts about a specific role."""
        results = []

        # Multiple search strategies
        search_queries = [
            f'site:linkedin.com/posts "{role}" "hiring" {location} 2026',
            f'site:linkedin.com/posts "{role}" "join my team" OR "I\'m hiring"',
            f'site:linkedin.com/posts "{role}" intern "DM me" OR "apply" 2026',
            f'site:linkedin.com/posts "excited" "{role}" "growing" team intern',
        ]

        for query in search_queries:
            encoded = quote_plus(query)
            url = f"https://html.duckduckgo.com/html/?q={encoded}"

            try:
                response = self.session.get(url, timeout=15)
                response.raise_for_status()
                soup = BeautifulSoup(response.text, "lxml")

                for result in soup.select(".result")[:max_results]:
                    title_el = result.select_one(".result__title a")
                    snippet_el = result.select_one(".result__snippet")

                    if not title_el:
                        continue

                    result_url = title_el.get("href", "")
                    title = title_el.get_text(strip=True)
                    snippet = snippet_el.get_text(strip=True) if snippet_el else ""

                    # Only include LinkedIn post URLs
                    if "linkedin.com/posts" not in result_url:
                        continue

                    # Check for hiring signals
                    combined_text = f"{title} {snippet}".lower()
                    detected_signals = [
                        signal for signal in self.HIRING_SIGNALS
                        if signal in combined_text
                    ]

                    results.append({
                        "title": title,
                        "url": result_url,
                        "snippet": snippet,
                        "hiring_signals": detected_signals,
                        "hiring_manager": self._extract_name_from_title(title),
                        "role": role,
                        "source": "linkedin_post",
                    })

                time.sleep(2)  # Rate limiting
            except requests.RequestException as e:
                logger.error(f"LinkedIn post search failed for query: {e}")

        # Deduplicate
        seen = set()
        unique = []
        for r in results:
            if r["url"] not in seen:
                seen.add(r["url"])
                unique.append(r)

        return unique

    def search_all_roles(self):
        """Search for all target roles across all locations."""
        all_posts = []

        for role in Config.TARGET_ROLES:
            for location in Config.TARGET_LOCATIONS:
                logger.info(f"Searching LinkedIn posts: {role} in {location}")
                posts = self.search_linkedin_posts(role, location)
                all_posts.extend(posts)
                time.sleep(1)

        # Final dedup
        seen = set()
        unique = []
        for p in all_posts:
            if p["url"] not in seen:
                seen.add(p["url"])
                unique.append(p)

        logger.info(f"Found {len(unique)} unique LinkedIn hiring posts")
        return unique

    def _extract_name_from_title(self, title):
        """Try to extract the poster's name from the search result title."""
        # LinkedIn post titles are usually "Name on LinkedIn: ..."
        match = re.match(r"^(.+?)\s+on\s+LinkedIn", title)
        if match:
            return match.group(1).strip()
        return ""

    def parse_post_details(self, url):
        """Try to extract details from a LinkedIn post URL.

        Note: LinkedIn heavily restricts scraping. This attempts to get
        publicly visible content without authentication.
        """
        try:
            response = self.session.get(url, timeout=10)
            if response.status_code != 200:
                return None

            soup = BeautifulSoup(response.text, "lxml")

            # Try to get meta description (often contains post preview)
            meta_desc = soup.find("meta", {"name": "description"})
            description = meta_desc.get("content", "") if meta_desc else ""

            # Try to get the poster's info
            meta_title = soup.find("meta", {"property": "og:title"})
            poster = meta_title.get("content", "") if meta_title else ""

            return {
                "description": description,
                "poster": poster,
                "url": url,
            }
        except requests.RequestException as e:
            logger.error(f"Failed to parse LinkedIn post {url}: {e}")
            return None
