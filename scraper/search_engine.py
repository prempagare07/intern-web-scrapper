"""
Search engine scraper for finding internship postings via Google Custom Search API
and fallback web scraping.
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


class SearchEngineScraper:
    """Scrapes internship postings using Google Custom Search API and web scraping."""

    GOOGLE_API_URL = "https://www.googleapis.com/customsearch/v1"
    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    def __init__(self):
        self.api_key = Config.GOOGLE_API_KEY
        self.cse_id = Config.GOOGLE_CSE_ID
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)

    def search_google_api(self, query, num_results=10):
        """Search using Google Custom Search JSON API."""
        if not self.api_key or not self.cse_id:
            logger.warning("Google API credentials not configured, skipping API search")
            return []

        results = []
        try:
            params = {
                "key": self.api_key,
                "cx": self.cse_id,
                "q": query,
                "num": min(num_results, 10),
                "dateRestrict": "m1",  # last month
            }
            response = self.session.get(self.GOOGLE_API_URL, params=params, timeout=15)
            response.raise_for_status()
            data = response.json()

            for item in data.get("items", []):
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("link", ""),
                    "snippet": item.get("snippet", ""),
                    "source": "google_api",
                })
        except requests.RequestException as e:
            logger.error(f"Google API search failed: {e}")

        return results

    def search_web_scrape(self, query, num_results=20):
        """Fallback: scrape search results from DuckDuckGo HTML."""
        results = []
        encoded_query = quote_plus(query)
        url = f"https://html.duckduckgo.com/html/?q={encoded_query}"

        try:
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "lxml")

            for result in soup.select(".result")[:num_results]:
                title_el = result.select_one(".result__title a")
                snippet_el = result.select_one(".result__snippet")
                if title_el:
                    results.append({
                        "title": title_el.get_text(strip=True),
                        "url": title_el.get("href", ""),
                        "snippet": snippet_el.get_text(strip=True) if snippet_el else "",
                        "source": "duckduckgo",
                    })
        except requests.RequestException as e:
            logger.error(f"DuckDuckGo scrape failed: {e}")

        return results

    def build_linkedin_queries(self):
        """Build search queries targeting LinkedIn hiring manager posts."""
        queries = []
        date_filter = (datetime.now(timezone.utc) - timedelta(days=30)).strftime("%Y-%m-%d")

        for role in Config.TARGET_ROLES:
            # Pattern A: Direct hiring intent
            for phrase in Config.LINKEDIN_SEARCH_PATTERNS["direct_intent"]:
                q = f'site:linkedin.com/posts "{role}" {phrase} -intitle:jobs after:{date_filter}'
                queries.append({"query": q, "pattern": "direct_intent", "role": role})

            # Pattern B: Call to action
            for phrase in Config.LINKEDIN_SEARCH_PATTERNS["call_to_action"]:
                for location in Config.TARGET_LOCATIONS[:3]:
                    q = (
                        f'site:linkedin.com/posts "{role}" {phrase} '
                        f'"hiring" {location} -intitle:jobs after:{date_filter}'
                    )
                    queries.append({"query": q, "pattern": "call_to_action", "role": role})

            # Pattern C: Team growth
            for phrase in Config.LINKEDIN_SEARCH_PATTERNS["team_growth"]:
                q = f'site:linkedin.com/posts {phrase} "{role}" -job -recruiter after:{date_filter}'
                queries.append({"query": q, "pattern": "team_growth", "role": role})

        return queries

    def build_job_board_queries(self):
        """Build search queries targeting job boards."""
        queries = []
        for role in Config.TARGET_ROLES:
            for industry in Config.TARGET_INDUSTRIES:
                q = f'{role} summer 2026 {industry} USA internship hiring'
                queries.append({"query": q, "role": role, "industry": industry})
        return queries

    def run_search(self, query, use_api=True):
        """Run a single search query, trying API first then fallback."""
        if use_api and self.api_key:
            results = self.search_google_api(query)
            if results:
                return results

        return self.search_web_scrape(query)

    def run_all_searches(self, delay_between=2.0):
        """Run all configured searches and return aggregated results."""
        all_results = []

        # LinkedIn hidden job market searches
        linkedin_queries = self.build_linkedin_queries()
        logger.info(f"Running {len(linkedin_queries)} LinkedIn post searches...")
        for qinfo in linkedin_queries:
            results = self.run_search(qinfo["query"])
            for r in results:
                r["role_category"] = qinfo["role"]
                r["source_type"] = "linkedin_post"
                r["pattern"] = qinfo["pattern"]
            all_results.extend(results)
            time.sleep(delay_between)

        # Job board searches
        board_queries = self.build_job_board_queries()
        logger.info(f"Running {len(board_queries)} job board searches...")
        for qinfo in board_queries:
            results = self.run_search(qinfo["query"])
            for r in results:
                r["role_category"] = qinfo["role"]
                r["industry"] = qinfo.get("industry", "")
                r["source_type"] = "job_board"
            all_results.extend(results)
            time.sleep(delay_between)

        # Deduplicate by URL
        seen_urls = set()
        unique_results = []
        for r in all_results:
            if r["url"] not in seen_urls:
                seen_urls.add(r["url"])
                unique_results.append(r)

        logger.info(f"Total unique results: {len(unique_results)}")
        return unique_results

    def extract_job_details_from_url(self, url):
        """Try to extract additional job details by visiting the URL."""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "lxml")

            # Extract text content
            text = soup.get_text(separator=" ", strip=True)

            # Try to extract common fields
            details = {
                "full_text": text[:5000],
                "company": "",
                "location": "",
                "salary": "",
            }

            # Look for salary patterns
            salary_match = re.search(
                r'\$[\d,]+(?:\s*[-–]\s*\$[\d,]+)?(?:\s*(?:per\s+)?(?:hour|hr|week|year|annually))?',
                text, re.IGNORECASE
            )
            if salary_match:
                details["salary"] = salary_match.group(0)

            return details
        except requests.RequestException as e:
            logger.error(f"Failed to extract details from {url}: {e}")
            return None
