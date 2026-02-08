#!/usr/bin/env python3
"""
Internship Tracker - Main Entry Point

Usage:
    python run.py                   # Start the dashboard web server
    python run.py --scrape          # Run scrapers and update database
    python run.py --match           # Run resume matching against all jobs
    python run.py --seed            # Seed database with initial job data
    python run.py --port 8080       # Start on custom port
"""

import argparse
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("tracker.log"),
    ],
)
logger = logging.getLogger(__name__)


def run_server(host="0.0.0.0", port=5000, debug=True):
    """Start the Flask dashboard server."""
    from dashboard.app import create_app
    app = create_app()
    logger.info(f"Starting dashboard at http://{host}:{port}")
    app.run(host=host, port=port, debug=debug)


def run_scrape():
    """Run all scrapers and save results to database."""
    from dashboard.app import create_app
    from database.models import Job, SearchLog, db
    from scraper.job_boards import JobBoardScraper
    from scraper.linkedin_scraper import LinkedInPostScraper
    from scraper.parser import JobParser

    app = create_app()
    with app.app_context():
        parser = JobParser()

        # Scrape GitHub tracker
        logger.info("Scraping GitHub internship tracker...")
        board_scraper = JobBoardScraper()
        github_results = board_scraper.scrape_github_tracker()
        parsed_github = parser.parse_results(github_results)

        new_count = 0
        for job_data in parsed_github:
            if not job_data.get("url"):
                continue
            existing = Job.query.filter_by(url=job_data["url"]).first()
            if not existing:
                job = Job(**{k: v for k, v in job_data.items() if hasattr(Job, k)})
                db.session.add(job)
                new_count += 1

        log = SearchLog(
            query="Full Scrape - GitHub Tracker",
            source="github_simplify",
            results_count=len(parsed_github),
            new_jobs_found=new_count,
        )
        db.session.add(log)

        # Scrape LinkedIn posts
        logger.info("Scraping LinkedIn hiring posts...")
        li_scraper = LinkedInPostScraper()
        li_results = li_scraper.search_all_roles()
        parsed_li = parser.parse_results(li_results)

        li_new = 0
        for job_data in parsed_li:
            if not job_data.get("url"):
                continue
            existing = Job.query.filter_by(url=job_data["url"]).first()
            if not existing:
                job = Job(**{k: v for k, v in job_data.items() if hasattr(Job, k)})
                db.session.add(job)
                li_new += 1

        log2 = SearchLog(
            query="Full Scrape - LinkedIn Posts",
            source="linkedin",
            results_count=len(parsed_li),
            new_jobs_found=li_new,
        )
        db.session.add(log2)

        db.session.commit()
        logger.info(f"Scrape complete: {new_count + li_new} new jobs added")


def run_match():
    """Run resume matching against all unmatched jobs."""
    from dashboard.app import create_app
    from database.models import Application, Job, Resume, db
    from matcher.resume_matcher import ResumeMatcher

    app = create_app()
    with app.app_context():
        matcher = ResumeMatcher()
        resumes = Resume.query.all()

        if not resumes:
            # Try scanning directory first
            dir_resumes = matcher.scan_resumes_directory()
            for r in dir_resumes:
                resume = Resume(
                    name=r["name"],
                    file_path=r["file_path"],
                    file_type=r["file_type"],
                    extracted_text=r["extracted_text"][:10000],
                    keywords=r["keywords_flat"],
                )
                db.session.add(resume)
            db.session.commit()
            resumes = Resume.query.all()

        if not resumes:
            logger.warning("No resumes found. Add resumes to the resumes/ directory.")
            return

        # Prepare resume data
        resumes_data = []
        for r in resumes:
            keywords = {}
            if r.keywords:
                for kw in r.keywords.split(","):
                    kw = kw.strip()
                    if kw:
                        keywords.setdefault("general", []).append(kw)
            resumes_data.append({"id": r.id, "name": r.name, "keywords": keywords})

        # Match unmatched jobs
        jobs = (
            Job.query
            .filter_by(is_active=True)
            .outerjoin(Application)
            .filter(Application.id.is_(None))
            .all()
        )

        matched = 0
        for job in jobs:
            job_data = {"keywords": job.keywords, "title": job.title, "description": job.description}
            best, score, kws = matcher.find_best_resume(resumes_data, job_data)
            if best and score > 20:
                app_record = Application(
                    job_id=job.id,
                    resume_id=best["id"],
                    status="ready",
                    match_score=score,
                    matched_keywords=", ".join(kws),
                )
                db.session.add(app_record)
                matched += 1

        db.session.commit()
        logger.info(f"Matched {matched} jobs with resumes")


def seed_database():
    """Seed the database with real internship data from web searches."""
    from dashboard.app import create_app
    from database.models import Job, db
    from seed_data import SEED_JOBS

    app = create_app()
    with app.app_context():
        db.create_all()
        new_count = 0
        for job_data in SEED_JOBS:
            existing = Job.query.filter_by(url=job_data["url"]).first()
            if not existing:
                job = Job(**job_data)
                db.session.add(job)
                new_count += 1
        db.session.commit()
        logger.info(f"Seeded {new_count} jobs into database")


def main():
    parser = argparse.ArgumentParser(description="Internship Tracker")
    parser.add_argument("--scrape", action="store_true", help="Run scrapers")
    parser.add_argument("--match", action="store_true", help="Run resume matching")
    parser.add_argument("--seed", action="store_true", help="Seed database with initial data")
    parser.add_argument("--host", default="0.0.0.0", help="Server host")
    parser.add_argument("--port", type=int, default=5000, help="Server port")
    parser.add_argument("--no-debug", action="store_true", help="Disable debug mode")
    args = parser.parse_args()

    if args.scrape:
        run_scrape()
    elif args.match:
        run_match()
    elif args.seed:
        seed_database()
    else:
        run_server(host=args.host, port=args.port, debug=not args.no_debug)


if __name__ == "__main__":
    main()
