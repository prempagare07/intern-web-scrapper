import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration."""

    # Flask
    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-change-in-production")
    DEBUG = os.getenv("FLASK_DEBUG", "true").lower() == "true"

    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///internship_tracker.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Google Custom Search API
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
    GOOGLE_CSE_ID = os.getenv("GOOGLE_CSE_ID", "")

    # Email
    EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS", "")
    EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")
    EMAIL_IMAP_SERVER = os.getenv("EMAIL_IMAP_SERVER", "imap.gmail.com")
    EMAIL_SMTP_SERVER = os.getenv("EMAIL_SMTP_SERVER", "smtp.gmail.com")

    # LinkedIn
    LINKEDIN_EMAIL = os.getenv("LINKEDIN_EMAIL", "")
    LINKEDIN_PASSWORD = os.getenv("LINKEDIN_PASSWORD", "")

    # Scraper
    SCRAPE_INTERVAL_HOURS = int(os.getenv("SCRAPE_INTERVAL_HOURS", "6"))
    MAX_RESULTS_PER_SEARCH = int(os.getenv("MAX_RESULTS_PER_SEARCH", "50"))

    # Target roles
    TARGET_ROLES = [
        "Software Engineering Intern",
        "Software Security Intern",
        "Product Security Intern",
        "SRE Intern",
        "Site Reliability Engineer Intern",
        "Data Engineer Intern",
    ]

    # Target industries
    TARGET_INDUSTRIES = ["SaaS", "Fintech", "HealthTech", "Cybersecurity", "Cloud"]

    # Target locations
    TARGET_LOCATIONS = [
        "San Francisco, CA",
        "New York, NY",
        "Seattle, WA",
        "Austin, TX",
        "Remote",
        "USA",
    ]

    # Search patterns for LinkedIn hidden job market
    LINKEDIN_SEARCH_PATTERNS = {
        "direct_intent": [
            '"I\'m hiring"',
            '"hiring a"',
            '"looking for a"',
            '"we are hiring"',
        ],
        "call_to_action": [
            '"DM me"',
            '"send me your resume"',
            '"email me"',
            '"apply now"',
        ],
        "team_growth": [
            '"excited to announce"',
            '"growing the team"',
            '"expanding our team"',
            '"new opening"',
        ],
    }

    # Resume directory
    RESUMES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resumes")
    DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
