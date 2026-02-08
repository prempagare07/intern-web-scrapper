"""
Job board scraper for Indeed, GitHub internship trackers, and other sources.
"""

import json
import logging
import re
import time
from urllib.parse import quote_plus

import requests
from bs4 import BeautifulSoup

from config import Config

logger = logging.getLogger(__name__)


class JobBoardScraper:
    """Scrapes job listings from various job boards and aggregators."""

    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
    }

    # Known internship tracker repositories on GitHub
    GITHUB_TRACKERS = [
        "https://raw.githubusercontent.com/SimplifyJobs/Summer2026-Internships/dev/.github/scripts/listings.json",
    ]

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)

    def scrape_github_tracker(self):
        """Scrape the SimplifyJobs GitHub internship tracker."""
        results = []

        for tracker_url in self.GITHUB_TRACKERS:
            try:
                response = self.session.get(tracker_url, timeout=15)
                if response.status_code != 200:
                    logger.warning(f"GitHub tracker returned {response.status_code}: {tracker_url}")
                    continue

                try:
                    listings = response.json()
                except json.JSONDecodeError:
                    logger.warning(f"Failed to parse JSON from {tracker_url}")
                    continue

                for listing in listings:
                    title = listing.get("title", "")
                    company = listing.get("company_name", "")
                    url = listing.get("url", "")
                    locations = listing.get("locations", [])
                    terms = listing.get("terms", [])
                    is_active = listing.get("active", True)
                    date_posted = listing.get("date_posted", "")

                    # Filter for US-based positions and relevant roles
                    location_str = ", ".join(locations) if isinstance(locations, list) else str(locations)
                    if not self._is_us_based(location_str):
                        continue

                    role_cat = self._categorize_role(title)
                    if not role_cat:
                        continue

                    results.append({
                        "title": title,
                        "company": company,
                        "url": url,
                        "location": location_str,
                        "role_category": role_cat,
                        "source": "github_simplify",
                        "source_type": "job_board",
                        "is_active": is_active,
                        "posted_date": date_posted,
                        "terms": terms,
                    })

                logger.info(f"Parsed {len(results)} US internships from GitHub tracker")

            except requests.RequestException as e:
                logger.error(f"Failed to scrape GitHub tracker: {e}")

        return results

    def scrape_indeed_search(self, role, location="United States", max_pages=3):
        """Scrape Indeed search results for internship listings."""
        results = []
        base_query = f"{role} summer 2026 internship"

        for page in range(max_pages):
            start = page * 10
            encoded_query = quote_plus(base_query)
            encoded_location = quote_plus(location)
            url = (
                f"https://www.indeed.com/jobs?"
                f"q={encoded_query}&l={encoded_location}&start={start}&fromage=30"
            )

            try:
                response = self.session.get(url, timeout=15)
                if response.status_code != 200:
                    logger.warning(f"Indeed returned {response.status_code}")
                    break

                soup = BeautifulSoup(response.text, "lxml")

                for card in soup.select(".job_seen_beacon, .jobsearch-ResultsList > li"):
                    title_el = card.select_one("h2 a, .jobTitle a")
                    company_el = card.select_one("[data-testid='company-name'], .companyName")
                    location_el = card.select_one("[data-testid='text-location'], .companyLocation")

                    if not title_el:
                        continue

                    job_title = title_el.get_text(strip=True)
                    job_url = title_el.get("href", "")
                    if job_url and not job_url.startswith("http"):
                        job_url = f"https://www.indeed.com{job_url}"

                    results.append({
                        "title": job_title,
                        "company": company_el.get_text(strip=True) if company_el else "",
                        "location": location_el.get_text(strip=True) if location_el else "",
                        "url": job_url,
                        "source": "indeed",
                        "source_type": "job_board",
                        "role_category": self._categorize_role(job_title) or role,
                    })

                time.sleep(2)  # Rate limiting
            except requests.RequestException as e:
                logger.error(f"Indeed scrape failed: {e}")
                break

        return results

    def scrape_builtin_search(self, role, max_results=20):
        """Scrape Built In job board search results."""
        results = []
        encoded = quote_plus(f"{role} intern summer 2026")
        url = f"https://builtin.com/jobs/search?q={encoded}"

        try:
            response = self.session.get(url, timeout=15)
            if response.status_code != 200:
                return results

            soup = BeautifulSoup(response.text, "lxml")

            for card in soup.select("[data-id], .job-card, .job-listing")[:max_results]:
                title_el = card.select_one("h2 a, .job-title a, a[href*='/job/']")
                company_el = card.select_one(".company-name, .job-company")
                location_el = card.select_one(".job-location, .location")

                if not title_el:
                    continue

                job_url = title_el.get("href", "")
                if job_url and not job_url.startswith("http"):
                    job_url = f"https://builtin.com{job_url}"

                results.append({
                    "title": title_el.get_text(strip=True),
                    "company": company_el.get_text(strip=True) if company_el else "",
                    "location": location_el.get_text(strip=True) if location_el else "",
                    "url": job_url,
                    "source": "builtin",
                    "source_type": "job_board",
                    "role_category": self._categorize_role(title_el.get_text()) or role,
                })

        except requests.RequestException as e:
            logger.error(f"Built In scrape failed: {e}")

        return results

    def scrape_all(self):
        """Run all job board scrapers and aggregate results."""
        all_results = []

        # GitHub tracker
        logger.info("Scraping GitHub internship tracker...")
        github_results = self.scrape_github_tracker()
        all_results.extend(github_results)

        # Indeed
        for role in Config.TARGET_ROLES:
            logger.info(f"Scraping Indeed for: {role}")
            indeed_results = self.scrape_indeed_search(role, max_pages=2)
            all_results.extend(indeed_results)
            time.sleep(3)

        # Deduplicate
        seen = set()
        unique = []
        for r in all_results:
            if r.get("url") and r["url"] not in seen:
                seen.add(r["url"])
                unique.append(r)

        logger.info(f"Total unique job board results: {len(unique)}")
        return unique

    def _categorize_role(self, title):
        """Categorize a job title into one of our target roles."""
        title_lower = title.lower()

        if any(kw in title_lower for kw in ["security", "cybersecurity", "infosec", "offensive"]):
            if "product" in title_lower:
                return "Product Security Intern"
            return "Software Security Intern"

        if any(kw in title_lower for kw in ["sre", "site reliability", "reliability"]):
            return "SRE Intern"

        if any(kw in title_lower for kw in ["data engineer", "data infrastructure", "data pipeline"]):
            return "Data Engineer Intern"

        if any(kw in title_lower for kw in [
            "software engineer", "software developer", "swe", "sde",
            "backend", "frontend", "full stack", "fullstack",
        ]):
            return "Software Engineering Intern"

        return ""

    def _is_us_based(self, location_str):
        """Check if a location string indicates a US-based position."""
        location_lower = location_str.lower()
        us_indicators = [
            "united states", "usa", "us", "remote",
            "california", "new york", "texas", "washington",
            "san francisco", "seattle", "austin", "nyc",
            "boston", "chicago", "denver", "atlanta",
            ", ca", ", ny", ", tx", ", wa", ", ma",
            ", il", ", co", ", ga", ", nc", ", va",
            ", or", ", pa", ", nj", ", md", ", dc",
        ]
        return any(indicator in location_lower for indicator in us_indicators)
