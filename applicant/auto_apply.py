"""
Auto-application module.
Handles automated form filling and application submission.

IMPORTANT: This module provides the framework for auto-applying.
Actual browser automation requires Selenium WebDriver and may need
manual CAPTCHA solving. Use responsibly and in compliance with
each site's terms of service.
"""

import json
import logging
from datetime import datetime, timezone

from config import Config

logger = logging.getLogger(__name__)


class AutoApplicant:
    """Handles automated job application form filling and submission."""

    def __init__(self, contact_info=None):
        self.contact_info = contact_info or {}
        self.driver = None

    def prepare_application_data(self, job, resume_data, contact_info=None):
        """Prepare the data needed to fill an application form.

        Returns a dict with all fields typically needed for an internship application.
        """
        info = contact_info or self.contact_info

        application_data = {
            "personal": {
                "first_name": info.get("name", "").split()[0] if info.get("name") else "",
                "last_name": " ".join(info.get("name", "").split()[1:]) if info.get("name") else "",
                "email": info.get("email", ""),
                "phone": info.get("phone", ""),
                "linkedin": info.get("linkedin", ""),
                "github": info.get("github", ""),
            },
            "job": {
                "title": job.get("title", ""),
                "company": job.get("company", ""),
                "url": job.get("url", ""),
            },
            "resume": {
                "file_path": resume_data.get("file_path", ""),
                "name": resume_data.get("name", ""),
            },
            "prepared_at": datetime.now(timezone.utc).isoformat(),
        }

        return application_data

    def auto_fill_application(self, job_url, application_data):
        """Attempt to auto-fill a job application form using Selenium.

        This is a framework that handles common application form patterns.
        Each job board (Greenhouse, Lever, Workday, etc.) has different forms.

        Returns:
            dict with status and details of the auto-fill attempt
        """
        result = {
            "status": "pending",
            "job_url": job_url,
            "fields_filled": [],
            "fields_failed": [],
            "requires_manual": [],
            "error": None,
        }

        # Detect the application platform
        platform = self._detect_platform(job_url)
        result["platform"] = platform

        if platform == "greenhouse":
            return self._fill_greenhouse(job_url, application_data, result)
        elif platform == "lever":
            return self._fill_lever(job_url, application_data, result)
        elif platform == "workday":
            return self._fill_workday(job_url, application_data, result)
        else:
            result["status"] = "manual_required"
            result["requires_manual"] = ["Unrecognized application platform"]
            logger.info(f"Manual application required for {job_url} (platform: {platform})")
            return result

    def _detect_platform(self, url):
        """Detect which ATS platform the application uses."""
        url_lower = url.lower()
        if "greenhouse.io" in url_lower or "boards.greenhouse" in url_lower:
            return "greenhouse"
        elif "lever.co" in url_lower or "jobs.lever" in url_lower:
            return "lever"
        elif "workday" in url_lower or "myworkdayjobs" in url_lower:
            return "workday"
        elif "icims" in url_lower:
            return "icims"
        elif "taleo" in url_lower:
            return "taleo"
        elif "indeed.com" in url_lower:
            return "indeed"
        elif "linkedin.com" in url_lower:
            return "linkedin"
        elif "smartrecruiters" in url_lower:
            return "smartrecruiters"
        return "unknown"

    def _init_driver(self):
        """Initialize Selenium WebDriver."""
        if self.driver:
            return self.driver

        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            from selenium.webdriver.chrome.service import Service
            from webdriver_manager.chrome import ChromeDriverManager

            options = Options()
            options.add_argument("--headless")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--window-size=1920,1080")

            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            return self.driver
        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {e}")
            return None

    def _fill_greenhouse(self, url, data, result):
        """Fill a Greenhouse application form."""
        driver = self._init_driver()
        if not driver:
            result["status"] = "error"
            result["error"] = "WebDriver not available"
            return result

        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support import expected_conditions as EC
            from selenium.webdriver.support.ui import WebDriverWait

            driver.get(url)
            wait = WebDriverWait(driver, 10)

            personal = data.get("personal", {})
            field_map = {
                "first_name": personal.get("first_name", ""),
                "last_name": personal.get("last_name", ""),
                "email": personal.get("email", ""),
                "phone": personal.get("phone", ""),
            }

            for field_name, value in field_map.items():
                if not value:
                    continue
                try:
                    field = wait.until(
                        EC.presence_of_element_located((By.ID, field_name))
                    )
                    field.clear()
                    field.send_keys(value)
                    result["fields_filled"].append(field_name)
                except Exception:
                    result["fields_failed"].append(field_name)

            # Upload resume
            resume_path = data.get("resume", {}).get("file_path", "")
            if resume_path:
                try:
                    upload = driver.find_element(By.CSS_SELECTOR, "input[type='file']")
                    upload.send_keys(resume_path)
                    result["fields_filled"].append("resume")
                except Exception:
                    result["requires_manual"].append("resume_upload")

            result["status"] = "filled"
            result["requires_manual"].append("review_and_submit")
            logger.info(f"Greenhouse form filled: {len(result['fields_filled'])} fields")

        except Exception as e:
            result["status"] = "error"
            result["error"] = str(e)
            logger.error(f"Greenhouse auto-fill failed: {e}")

        return result

    def _fill_lever(self, url, data, result):
        """Fill a Lever application form."""
        driver = self._init_driver()
        if not driver:
            result["status"] = "error"
            result["error"] = "WebDriver not available"
            return result

        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support import expected_conditions as EC
            from selenium.webdriver.support.ui import WebDriverWait

            driver.get(url)
            wait = WebDriverWait(driver, 10)

            # Find the apply button and click it
            try:
                apply_btn = wait.until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "a.postings-btn"))
                )
                apply_btn.click()
            except Exception:
                pass

            personal = data.get("personal", {})
            name = f"{personal.get('first_name', '')} {personal.get('last_name', '')}".strip()

            lever_fields = {
                "name": name,
                "email": personal.get("email", ""),
                "phone": personal.get("phone", ""),
                "urls[LinkedIn]": personal.get("linkedin", ""),
                "urls[GitHub]": personal.get("github", ""),
            }

            for field_name, value in lever_fields.items():
                if not value:
                    continue
                try:
                    field = wait.until(
                        EC.presence_of_element_located((By.NAME, field_name))
                    )
                    field.clear()
                    field.send_keys(value)
                    result["fields_filled"].append(field_name)
                except Exception:
                    result["fields_failed"].append(field_name)

            result["status"] = "filled"
            result["requires_manual"].append("review_and_submit")

        except Exception as e:
            result["status"] = "error"
            result["error"] = str(e)

        return result

    def _fill_workday(self, url, data, result):
        """Fill a Workday application form.
        Workday forms are complex and often require account creation.
        """
        result["status"] = "manual_required"
        result["requires_manual"] = [
            "Workday requires account creation",
            "Multi-step application process",
            "May require authentication",
        ]
        logger.info(f"Workday application requires manual handling: {url}")
        return result

    def cleanup(self):
        """Clean up WebDriver resources."""
        if self.driver:
            try:
                self.driver.quit()
            except Exception:
                pass
            self.driver = None
