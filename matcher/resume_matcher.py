"""
Resume matching engine.
Extracts keywords from resumes and scores them against job postings.
"""

import logging
import os
import re
from collections import Counter

from config import Config

logger = logging.getLogger(__name__)


class ResumeMatcher:
    """Matches resumes against job postings using keyword extraction and TF-IDF scoring."""

    # Skill categories and their weights for matching
    SKILL_WEIGHTS = {
        "languages": 1.5,
        "frameworks": 1.3,
        "cloud": 1.4,
        "data": 1.3,
        "security": 1.5,
        "sre": 1.4,
        "general": 1.0,
        "education": 0.8,
        "experience": 1.2,
    }

    EDUCATION_KEYWORDS = [
        "bachelor", "master", "phd", "computer science", "cs",
        "electrical engineering", "information technology",
        "data science", "cybersecurity", "mathematics",
    ]

    EXPERIENCE_KEYWORDS = [
        "intern", "internship", "project", "developed", "built",
        "implemented", "designed", "led", "managed", "contributed",
        "collaborated", "researched", "analyzed", "optimized",
    ]

    # Tech keywords (same as parser for consistency)
    TECH_KEYWORDS = {
        "languages": [
            "python", "java", "javascript", "typescript", "go", "golang",
            "rust", "c++", "c#", "ruby", "scala", "kotlin", "swift",
            "html", "css", "sql", "bash", "shell", "r", "matlab",
        ],
        "frameworks": [
            "react", "angular", "vue", "django", "flask", "spring",
            "node.js", "express", "fastapi", "tensorflow", "pytorch",
            "next.js", "svelte", "rails", "laravel", ".net",
        ],
        "cloud": [
            "aws", "gcp", "azure", "docker", "kubernetes", "terraform",
            "jenkins", "ci/cd", "github actions", "heroku", "vercel",
            "cloudflare", "lambda", "ec2", "s3",
        ],
        "data": [
            "sql", "nosql", "mongodb", "postgresql", "mysql", "redis",
            "kafka", "spark", "hadoop", "airflow", "dbt", "snowflake",
            "bigquery", "redshift", "pandas", "numpy", "etl", "data pipeline",
        ],
        "security": [
            "penetration testing", "vulnerability", "siem", "soc",
            "encryption", "authentication", "oauth", "zero trust",
            "firewall", "ids", "ips", "compliance", "owasp",
            "burp suite", "nmap", "wireshark", "metasploit",
        ],
        "sre": [
            "monitoring", "prometheus", "grafana", "datadog",
            "incident response", "sla", "slo", "sli",
            "reliability", "observability", "linux", "networking",
            "load balancing", "nginx", "haproxy",
        ],
        "general": [
            "agile", "scrum", "git", "rest api", "graphql",
            "microservices", "distributed systems", "algorithms",
            "data structures", "oop", "design patterns",
        ],
    }

    def __init__(self):
        self.resumes_dir = Config.RESUMES_DIR

    def extract_text_from_file(self, file_path):
        """Extract text content from a resume file (PDF, DOCX, or TXT)."""
        ext = os.path.splitext(file_path)[1].lower()

        if ext == ".txt":
            return self._read_text_file(file_path)
        elif ext == ".pdf":
            return self._read_pdf_file(file_path)
        elif ext == ".docx":
            return self._read_docx_file(file_path)
        else:
            logger.warning(f"Unsupported file format: {ext}")
            return ""

    def _read_text_file(self, path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            logger.error(f"Failed to read text file {path}: {e}")
            return ""

    def _read_pdf_file(self, path):
        try:
            from pdfminer.high_level import extract_text
            return extract_text(path)
        except ImportError:
            logger.warning("pdfminer.six not installed, cannot read PDF files")
            return ""
        except Exception as e:
            logger.error(f"Failed to read PDF file {path}: {e}")
            return ""

    def _read_docx_file(self, path):
        try:
            from docx import Document
            doc = Document(path)
            return "\n".join(para.text for para in doc.paragraphs)
        except ImportError:
            logger.warning("python-docx not installed, cannot read DOCX files")
            return ""
        except Exception as e:
            logger.error(f"Failed to read DOCX file {path}: {e}")
            return ""

    def extract_keywords(self, text):
        """Extract categorized keywords from text."""
        text_lower = text.lower()
        found = {}

        for category, keywords in self.TECH_KEYWORDS.items():
            matches = [kw for kw in keywords if kw in text_lower]
            if matches:
                found[category] = matches

        # Education keywords
        edu_matches = [kw for kw in self.EDUCATION_KEYWORDS if kw in text_lower]
        if edu_matches:
            found["education"] = edu_matches

        # Experience keywords
        exp_matches = [kw for kw in self.EXPERIENCE_KEYWORDS if kw in text_lower]
        if exp_matches:
            found["experience"] = exp_matches

        return found

    def extract_contact_info(self, text):
        """Extract contact information from resume text."""
        info = {
            "name": "",
            "email": "",
            "phone": "",
            "linkedin": "",
            "github": "",
        }

        # Email
        email_match = re.search(r'[\w.+-]+@[\w-]+\.[\w.-]+', text)
        if email_match:
            info["email"] = email_match.group(0)

        # Phone
        phone_match = re.search(r'(?:\+1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
        if phone_match:
            info["phone"] = phone_match.group(0)

        # LinkedIn
        linkedin_match = re.search(r'linkedin\.com/in/[\w-]+', text)
        if linkedin_match:
            info["linkedin"] = f"https://{linkedin_match.group(0)}"

        # GitHub
        github_match = re.search(r'github\.com/[\w-]+', text)
        if github_match:
            info["github"] = f"https://{github_match.group(0)}"

        # Name (first line that looks like a name)
        lines = text.strip().split('\n')
        for line in lines[:5]:
            line = line.strip()
            if line and len(line.split()) <= 4 and not re.search(r'[@\d]', line):
                info["name"] = line
                break

        return info

    def score_match(self, resume_keywords, job_keywords_str, job_title="", job_description=""):
        """Calculate match score between resume keywords and job posting.

        Returns a score from 0-100 and a list of matched keywords.
        """
        if not resume_keywords:
            return 0.0, []

        # Parse job keywords
        job_kw_set = set()
        if job_keywords_str:
            job_kw_set = {kw.strip().lower() for kw in job_keywords_str.split(",") if kw.strip()}

        # Also extract keywords from title and description
        job_text = f"{job_title} {job_description}".lower()
        for category, keywords in self.TECH_KEYWORDS.items():
            for kw in keywords:
                if kw in job_text:
                    job_kw_set.add(kw)

        if not job_kw_set:
            return 0.0, []

        # Calculate weighted match score
        total_weight = 0
        matched_weight = 0
        matched_keywords = []

        for category, resume_kws in resume_keywords.items():
            weight = self.SKILL_WEIGHTS.get(category, 1.0)
            resume_kw_set = set(kw.lower() for kw in resume_kws)

            for kw in job_kw_set:
                total_weight += weight
                if kw in resume_kw_set:
                    matched_weight += weight
                    matched_keywords.append(kw)

        if total_weight == 0:
            return 0.0, []

        score = (matched_weight / total_weight) * 100

        # Bonus for role category match
        role_bonus = 0
        all_resume_kws = set()
        for kws in resume_keywords.values():
            all_resume_kws.update(kw.lower() for kw in kws)

        job_title_lower = job_title.lower()
        if "security" in job_title_lower and any("security" in kw for kw in all_resume_kws):
            role_bonus = 10
        elif "sre" in job_title_lower and any("monitoring" in kw or "reliability" in kw for kw in all_resume_kws):
            role_bonus = 10
        elif "data" in job_title_lower and any("data" in kw or "sql" in kw for kw in all_resume_kws):
            role_bonus = 10

        score = min(100, score + role_bonus)
        return round(score, 1), matched_keywords

    def find_best_resume(self, resumes_data, job):
        """Find the best matching resume for a given job.

        Args:
            resumes_data: list of dicts with 'id', 'keywords' (dict), 'name'
            job: dict with 'keywords', 'title', 'description'

        Returns:
            (best_resume_data, score, matched_keywords) or (None, 0, [])
        """
        best_match = None
        best_score = 0
        best_keywords = []

        for resume in resumes_data:
            score, matched = self.score_match(
                resume.get("keywords", {}),
                job.get("keywords", ""),
                job.get("title", ""),
                job.get("description", ""),
            )

            if score > best_score:
                best_score = score
                best_match = resume
                best_keywords = matched

        return best_match, best_score, best_keywords

    def scan_resumes_directory(self):
        """Scan the resumes directory and return info about available resumes."""
        resumes = []
        if not os.path.exists(self.resumes_dir):
            os.makedirs(self.resumes_dir, exist_ok=True)
            return resumes

        for filename in os.listdir(self.resumes_dir):
            filepath = os.path.join(self.resumes_dir, filename)
            if not os.path.isfile(filepath):
                continue

            ext = os.path.splitext(filename)[1].lower()
            if ext not in (".pdf", ".docx", ".txt"):
                continue

            text = self.extract_text_from_file(filepath)
            keywords = self.extract_keywords(text)
            contact_info = self.extract_contact_info(text)

            flat_keywords = []
            for kws in keywords.values():
                flat_keywords.extend(kws)

            resumes.append({
                "name": os.path.splitext(filename)[0],
                "file_path": filepath,
                "file_type": ext[1:],
                "extracted_text": text,
                "keywords": keywords,
                "keywords_flat": ", ".join(sorted(set(flat_keywords))),
                "contact_info": contact_info,
            })

        return resumes
