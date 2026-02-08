"""
Dashboard routes for the internship tracker.
"""

import json
import os
from datetime import datetime, timezone

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for

from config import Config
from database.models import Application, Job, Resume, SearchLog, db
from matcher.resume_matcher import ResumeMatcher

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def dashboard():
    """Main dashboard showing overview statistics."""
    total_jobs = Job.query.filter_by(is_active=True).count()
    total_applications = Application.query.count()
    applied_count = Application.query.filter_by(status="applied").count()
    interview_count = Application.query.filter_by(status="interview").count()
    offer_count = Application.query.filter_by(status="offer").count()
    rejected_count = Application.query.filter_by(status="rejected").count()
    pending_count = Application.query.filter_by(status="pending").count()

    # Role breakdown
    role_stats = {}
    for role in Config.TARGET_ROLES:
        count = Job.query.filter(Job.role_category.ilike(f"%{role}%")).count()
        if count > 0:
            role_stats[role] = count

    # Recent applications
    recent_apps = (
        Application.query
        .order_by(Application.created_at.desc())
        .limit(10)
        .all()
    )

    # Recent jobs
    recent_jobs = (
        Job.query
        .filter_by(is_active=True)
        .order_by(Job.scraped_at.desc())
        .limit(10)
        .all()
    )

    return render_template(
        "dashboard.html",
        total_jobs=total_jobs,
        total_applications=total_applications,
        applied_count=applied_count,
        interview_count=interview_count,
        offer_count=offer_count,
        rejected_count=rejected_count,
        pending_count=pending_count,
        role_stats=role_stats,
        recent_apps=recent_apps,
        recent_jobs=recent_jobs,
    )


@main_bp.route("/jobs")
def jobs_list():
    """List all scraped jobs with filtering."""
    page = request.args.get("page", 1, type=int)
    per_page = 20
    role_filter = request.args.get("role", "")
    source_filter = request.args.get("source", "")
    search_query = request.args.get("q", "")

    query = Job.query.filter_by(is_active=True)

    if role_filter:
        query = query.filter(Job.role_category.ilike(f"%{role_filter}%"))
    if source_filter:
        query = query.filter(Job.source == source_filter)
    if search_query:
        query = query.filter(
            db.or_(
                Job.title.ilike(f"%{search_query}%"),
                Job.company.ilike(f"%{search_query}%"),
                Job.description.ilike(f"%{search_query}%"),
            )
        )

    jobs = query.order_by(Job.scraped_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    # Get unique sources for filter dropdown
    sources = db.session.query(Job.source).distinct().all()
    sources = [s[0] for s in sources if s[0]]

    return render_template(
        "jobs.html",
        jobs=jobs,
        role_filter=role_filter,
        source_filter=source_filter,
        search_query=search_query,
        sources=sources,
        roles=Config.TARGET_ROLES,
    )


@main_bp.route("/jobs/<int:job_id>")
def job_detail(job_id):
    """Show details for a specific job."""
    job = Job.query.get_or_404(job_id)
    applications = Application.query.filter_by(job_id=job_id).all()

    # Get match scores if resumes exist
    matcher = ResumeMatcher()
    resumes = Resume.query.all()
    matches = []
    for resume in resumes:
        keywords = {}
        if resume.keywords:
            for pair in resume.keywords.split(","):
                pair = pair.strip()
                if pair:
                    keywords.setdefault("general", []).append(pair)
        score, matched = matcher.score_match(
            keywords, job.keywords, job.title, job.description
        )
        matches.append({
            "resume": resume,
            "score": score,
            "matched_keywords": matched,
        })
    matches.sort(key=lambda x: x["score"], reverse=True)

    return render_template(
        "job_detail.html",
        job=job,
        applications=applications,
        matches=matches,
    )


@main_bp.route("/applications")
def applications_list():
    """List all applications with status tracking."""
    page = request.args.get("page", 1, type=int)
    status_filter = request.args.get("status", "")

    query = Application.query

    if status_filter:
        query = query.filter_by(status=status_filter)

    applications = query.order_by(Application.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )

    # Status counts
    status_counts = {}
    for status in ["pending", "ready", "applied", "interview", "rejected", "offer", "withdrawn"]:
        status_counts[status] = Application.query.filter_by(status=status).count()

    return render_template(
        "applications.html",
        applications=applications,
        status_filter=status_filter,
        status_counts=status_counts,
    )


@main_bp.route("/applications/<int:app_id>/update", methods=["POST"])
def update_application(app_id):
    """Update application status."""
    application = Application.query.get_or_404(app_id)
    new_status = request.form.get("status", "")
    notes = request.form.get("notes", "")

    if new_status:
        application.status = new_status
        application.status_updated_at = datetime.now(timezone.utc)
    if notes:
        application.notes = notes

    if new_status == "applied" and not application.applied_at:
        application.applied_at = datetime.now(timezone.utc)

    db.session.commit()
    flash(f"Application status updated to: {new_status}", "success")
    return redirect(url_for("main.applications_list"))


@main_bp.route("/apply/<int:job_id>", methods=["POST"])
def create_application(job_id):
    """Create a new application for a job."""
    job = Job.query.get_or_404(job_id)
    resume_id = request.form.get("resume_id", type=int)

    # Check if already applied
    existing = Application.query.filter_by(job_id=job_id).first()
    if existing:
        flash("Application already exists for this job", "warning")
        return redirect(url_for("main.job_detail", job_id=job_id))

    # Calculate match score
    match_score = 0.0
    matched_keywords = ""
    if resume_id:
        resume = Resume.query.get(resume_id)
        if resume:
            matcher = ResumeMatcher()
            keywords = {}
            if resume.keywords:
                for kw in resume.keywords.split(","):
                    kw = kw.strip()
                    if kw:
                        keywords.setdefault("general", []).append(kw)
            score, matched = matcher.score_match(
                keywords, job.keywords, job.title, job.description
            )
            match_score = score
            matched_keywords = ", ".join(matched)

    application = Application(
        job_id=job_id,
        resume_id=resume_id,
        status="pending",
        match_score=match_score,
        matched_keywords=matched_keywords,
    )
    db.session.add(application)
    db.session.commit()

    flash(f"Application created for {job.title} at {job.company}", "success")
    return redirect(url_for("main.applications_list"))


@main_bp.route("/resumes")
def resumes_list():
    """List all uploaded resumes."""
    resumes = Resume.query.order_by(Resume.created_at.desc()).all()

    # Also scan directory for new resumes
    matcher = ResumeMatcher()
    dir_resumes = matcher.scan_resumes_directory()

    return render_template(
        "resumes.html",
        resumes=resumes,
        dir_resumes=dir_resumes,
    )


@main_bp.route("/resumes/scan", methods=["POST"])
def scan_resumes():
    """Scan resumes directory and import new resumes."""
    matcher = ResumeMatcher()
    dir_resumes = matcher.scan_resumes_directory()

    imported = 0
    for r in dir_resumes:
        existing = Resume.query.filter_by(file_path=r["file_path"]).first()
        if not existing:
            resume = Resume(
                name=r["name"],
                file_path=r["file_path"],
                file_type=r["file_type"],
                extracted_text=r["extracted_text"][:10000],
                keywords=r["keywords_flat"],
                target_roles=", ".join(Config.TARGET_ROLES),
            )
            db.session.add(resume)
            imported += 1

    db.session.commit()
    flash(f"Imported {imported} new resume(s)", "success")
    return redirect(url_for("main.resumes_list"))


@main_bp.route("/scrape", methods=["POST"])
def trigger_scrape():
    """Trigger a new scraping run."""
    from scraper.job_boards import JobBoardScraper
    from scraper.parser import JobParser

    scraper = JobBoardScraper()
    parser = JobParser()

    results = scraper.scrape_github_tracker()
    parsed = parser.parse_results(results)

    new_count = 0
    for job_data in parsed:
        existing = Job.query.filter_by(url=job_data["url"]).first()
        if not existing and job_data["url"]:
            job = Job(
                title=job_data["title"],
                company=job_data["company"],
                location=job_data["location"],
                description=job_data["description"],
                url=job_data["url"],
                source=job_data["source"],
                source_type=job_data["source_type"],
                role_category=job_data["role_category"],
                industry=job_data["industry"],
                salary_info=job_data["salary_info"],
                keywords=job_data["keywords"],
                hiring_manager=job_data["hiring_manager"],
                is_active=job_data["is_active"],
            )
            db.session.add(job)
            new_count += 1

    # Log the search
    log = SearchLog(
        query="GitHub Tracker Scrape",
        source="github_simplify",
        results_count=len(parsed),
        new_jobs_found=new_count,
    )
    db.session.add(log)
    db.session.commit()

    flash(f"Scrape complete: {len(parsed)} results, {new_count} new jobs added", "success")
    return redirect(url_for("main.jobs_list"))


@main_bp.route("/auto-match", methods=["POST"])
def auto_match():
    """Auto-match all unmatched jobs with best resumes."""
    matcher = ResumeMatcher()
    resumes = Resume.query.all()

    if not resumes:
        flash("No resumes found. Please upload resumes first.", "warning")
        return redirect(url_for("main.resumes_list"))

    # Prepare resume data
    resumes_data = []
    for r in resumes:
        keywords = {}
        if r.keywords:
            for kw in r.keywords.split(","):
                kw = kw.strip()
                if kw:
                    keywords.setdefault("general", []).append(kw)
        resumes_data.append({
            "id": r.id,
            "name": r.name,
            "keywords": keywords,
        })

    # Match against all jobs without applications
    jobs_without_apps = (
        Job.query
        .filter_by(is_active=True)
        .outerjoin(Application)
        .filter(Application.id.is_(None))
        .all()
    )

    matched_count = 0
    for job in jobs_without_apps:
        job_data = {
            "keywords": job.keywords,
            "title": job.title,
            "description": job.description,
        }
        best_resume, score, matched_kws = matcher.find_best_resume(resumes_data, job_data)

        if best_resume and score > 20:  # Minimum threshold
            app = Application(
                job_id=job.id,
                resume_id=best_resume["id"],
                status="ready",
                match_score=score,
                matched_keywords=", ".join(matched_kws),
            )
            db.session.add(app)
            matched_count += 1

    db.session.commit()
    flash(f"Auto-matched {matched_count} jobs with resumes", "success")
    return redirect(url_for("main.applications_list"))


# --- API Endpoints ---

@main_bp.route("/api/stats")
def api_stats():
    """API endpoint for dashboard statistics."""
    return jsonify({
        "total_jobs": Job.query.filter_by(is_active=True).count(),
        "total_applications": Application.query.count(),
        "by_status": {
            status: Application.query.filter_by(status=status).count()
            for status in ["pending", "ready", "applied", "interview", "rejected", "offer"]
        },
        "by_role": {
            role: Job.query.filter(Job.role_category.ilike(f"%{role}%")).count()
            for role in Config.TARGET_ROLES
        },
    })


@main_bp.route("/api/jobs")
def api_jobs():
    """API endpoint for jobs listing."""
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 50, type=int)
    jobs = Job.query.filter_by(is_active=True).paginate(
        page=page, per_page=per_page, error_out=False
    )
    return jsonify({
        "jobs": [j.to_dict() for j in jobs.items],
        "total": jobs.total,
        "pages": jobs.pages,
        "current_page": jobs.page,
    })


@main_bp.route("/api/applications")
def api_applications():
    """API endpoint for applications listing."""
    apps = Application.query.order_by(Application.created_at.desc()).all()
    return jsonify({
        "applications": [a.to_dict() for a in apps],
        "total": len(apps),
    })
