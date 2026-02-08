from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Job(db.Model):
    """Represents a scraped internship job posting."""

    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    company = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(200), default="")
    description = db.Column(db.Text, default="")
    url = db.Column(db.String(500), unique=True, nullable=False)
    source = db.Column(db.String(100), default="")  # linkedin, indeed, google, etc.
    source_type = db.Column(db.String(50), default="job_board")  # job_board, linkedin_post, direct
    role_category = db.Column(db.String(100), default="")  # SWE, Security, SRE, Data
    industry = db.Column(db.String(100), default="")
    salary_info = db.Column(db.String(200), default="")
    posted_date = db.Column(db.DateTime, nullable=True)
    scraped_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    is_active = db.Column(db.Boolean, default=True)
    keywords = db.Column(db.Text, default="")  # comma-separated keywords
    hiring_manager = db.Column(db.String(200), default="")  # for LinkedIn posts

    # Relationship
    applications = db.relationship("Application", backref="job", lazy=True)

    def __repr__(self):
        return f"<Job {self.title} @ {self.company}>"

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "company": self.company,
            "location": self.location,
            "description": self.description,
            "url": self.url,
            "source": self.source,
            "source_type": self.source_type,
            "role_category": self.role_category,
            "industry": self.industry,
            "salary_info": self.salary_info,
            "posted_date": self.posted_date.isoformat() if self.posted_date else None,
            "scraped_at": self.scraped_at.isoformat() if self.scraped_at else None,
            "is_active": self.is_active,
            "keywords": self.keywords,
            "hiring_manager": self.hiring_manager,
        }


class Resume(db.Model):
    """Represents a resume in the application pool."""

    __tablename__ = "resumes"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)  # e.g., "SWE_Resume", "Security_Resume"
    file_path = db.Column(db.String(500), nullable=False)
    file_type = db.Column(db.String(10), default="pdf")  # pdf, docx, txt
    extracted_text = db.Column(db.Text, default="")
    keywords = db.Column(db.Text, default="")  # comma-separated extracted keywords
    target_roles = db.Column(db.String(500), default="")  # comma-separated target roles
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))

    # Relationship
    applications = db.relationship("Application", backref="resume", lazy=True)

    def __repr__(self):
        return f"<Resume {self.name}>"

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "file_path": self.file_path,
            "file_type": self.file_type,
            "keywords": self.keywords,
            "target_roles": self.target_roles,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Application(db.Model):
    """Tracks job applications and their status."""

    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"), nullable=False)
    resume_id = db.Column(db.Integer, db.ForeignKey("resumes.id"), nullable=True)
    status = db.Column(db.String(50), default="pending")
    # Status values: pending, ready, applied, interview, rejected, offer, withdrawn
    match_score = db.Column(db.Float, default=0.0)  # 0-100 score
    matched_keywords = db.Column(db.Text, default="")  # keywords that matched
    applied_at = db.Column(db.DateTime, nullable=True)
    status_updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    notes = db.Column(db.Text, default="")
    auto_filled_data = db.Column(db.Text, default="")  # JSON of auto-filled form data
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f"<Application {self.id} - {self.status}>"

    def to_dict(self):
        return {
            "id": self.id,
            "job_id": self.job_id,
            "resume_id": self.resume_id,
            "status": self.status,
            "match_score": self.match_score,
            "matched_keywords": self.matched_keywords,
            "applied_at": self.applied_at.isoformat() if self.applied_at else None,
            "status_updated_at": self.status_updated_at.isoformat() if self.status_updated_at else None,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "job": self.job.to_dict() if self.job else None,
            "resume": self.resume.to_dict() if self.resume else None,
        }


class SearchLog(db.Model):
    """Logs each scraping search run."""

    __tablename__ = "search_logs"

    id = db.Column(db.Integer, primary_key=True)
    query = db.Column(db.Text, nullable=False)
    source = db.Column(db.String(100), default="")
    results_count = db.Column(db.Integer, default=0)
    new_jobs_found = db.Column(db.Integer, default=0)
    searched_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f"<SearchLog {self.query[:50]}... ({self.results_count} results)>"
