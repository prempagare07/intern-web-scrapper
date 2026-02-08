"""
Job data parser and normalizer.
Converts raw scraped data into structured job records.
"""

import logging
import re
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class JobParser:
    """Parses and normalizes scraped job data."""

    # Keywords to extract from job descriptions
    TECH_KEYWORDS = {
        "languages": [
            "python", "java", "javascript", "typescript", "go", "golang",
            "rust", "c++", "c#", "ruby", "scala", "kotlin", "swift",
        ],
        "frameworks": [
            "react", "angular", "vue", "django", "flask", "spring",
            "node.js", "express", "fastapi", "tensorflow", "pytorch",
        ],
        "cloud": [
            "aws", "gcp", "azure", "docker", "kubernetes", "terraform",
            "jenkins", "ci/cd", "github actions",
        ],
        "data": [
            "sql", "nosql", "mongodb", "postgresql", "mysql", "redis",
            "kafka", "spark", "hadoop", "airflow", "dbt", "snowflake",
            "bigquery", "redshift", "pandas", "numpy",
        ],
        "security": [
            "penetration testing", "vulnerability", "siem", "soc",
            "encryption", "authentication", "oauth", "zero trust",
            "firewall", "ids", "ips", "compliance", "owasp",
        ],
        "sre": [
            "monitoring", "prometheus", "grafana", "datadog",
            "incident response", "sla", "slo", "sli",
            "reliability", "observability", "linux", "networking",
        ],
        "general": [
            "agile", "scrum", "git", "rest api", "graphql",
            "microservices", "distributed systems",
        ],
    }

    def parse_raw_result(self, raw):
        """Convert a raw search result into a normalized job record."""
        return {
            "title": self._clean_text(raw.get("title", "")),
            "company": self._extract_company(raw),
            "location": self._clean_text(raw.get("location", "")),
            "description": self._clean_text(raw.get("snippet", raw.get("description", ""))),
            "url": raw.get("url", ""),
            "source": raw.get("source", "unknown"),
            "source_type": raw.get("source_type", "job_board"),
            "role_category": raw.get("role_category", ""),
            "industry": raw.get("industry", ""),
            "salary_info": raw.get("salary", ""),
            "hiring_manager": raw.get("hiring_manager", ""),
            "keywords": self._extract_keywords(raw),
            "posted_date": self._parse_date(raw.get("posted_date")),
            "is_active": raw.get("is_active", True),
        }

    def parse_results(self, raw_results):
        """Parse a list of raw results into normalized job records."""
        parsed = []
        for raw in raw_results:
            try:
                parsed.append(self.parse_raw_result(raw))
            except Exception as e:
                logger.error(f"Failed to parse result: {e}")
        return parsed

    def _clean_text(self, text):
        """Clean and normalize text."""
        if not text:
            return ""
        text = re.sub(r'\s+', ' ', text).strip()
        return text[:5000]  # Limit length

    def _extract_company(self, raw):
        """Extract company name from various fields."""
        company = raw.get("company", "")
        if company:
            return self._clean_text(company)

        # Try to extract from title (common in LinkedIn posts)
        title = raw.get("title", "")
        # "Name at Company on LinkedIn" pattern
        match = re.search(r'at\s+([^|]+?)(?:\s+on\s+LinkedIn|\s*$)', title)
        if match:
            return match.group(1).strip()

        return ""

    def _extract_keywords(self, raw):
        """Extract relevant keywords from the job data."""
        text = f"{raw.get('title', '')} {raw.get('snippet', '')} {raw.get('description', '')}".lower()
        found_keywords = set()

        for category, keywords in self.TECH_KEYWORDS.items():
            for kw in keywords:
                if kw in text:
                    found_keywords.add(kw)

        return ", ".join(sorted(found_keywords))

    def _parse_date(self, date_str):
        """Parse various date formats into datetime."""
        if not date_str:
            return None
        if isinstance(date_str, datetime):
            return date_str

        date_formats = [
            "%Y-%m-%d",
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%dT%H:%M:%SZ",
            "%m/%d/%Y",
            "%B %d, %Y",
        ]
        for fmt in date_formats:
            try:
                return datetime.strptime(str(date_str), fmt).replace(tzinfo=timezone.utc)
            except ValueError:
                continue

        return None
