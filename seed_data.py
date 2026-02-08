"""
Seed data for the internship tracker database.
Contains real internship postings discovered via web scraping.
"""

from datetime import datetime, timezone

SEED_JOBS = [
    # === SOFTWARE ENGINEERING INTERN ===
    {
        "title": "Summer 2026 Intern - Software Engineer",
        "company": "Salesforce",
        "location": "San Francisco, CA / Seattle, WA / New York, NY / Bellevue, WA",
        "description": (
            "Salesforce is offering a Summer 2026 Software Engineering internship. "
            "Only current university students graduating December 2026 and later are eligible. "
            "Work on real projects that impact millions of users across the Salesforce platform."
        ),
        "url": "https://careers.salesforce.com/en/jobs/jr308796/summer-2026-intern-software-engineer/",
        "source": "salesforce_careers",
        "source_type": "job_board",
        "role_category": "Software Engineering Intern",
        "industry": "SaaS",
        "salary_info": "",
        "keywords": "python, java, javascript, rest api, sql, agile, git, microservices, distributed systems",
        "hiring_manager": "",
        "is_active": True,
    },
    {
        "title": "Software Engineering Intern (Summer 2026)",
        "company": "Cadence Solutions",
        "location": "Remote, USA",
        "description": (
            "Cadence is hiring a Remote Software Engineering Intern for Summer 2026. "
            "Build and enhance the core of their remote patient monitoring platform. "
            "Take ownership of a project end-to-end from design to large-scale rollout. "
            "Pursuing BS/MS in Computer Science with graduation Dec 2026 or May 2027."
        ),
        "url": "https://builtin.com/job/software-engineering-intern-summer-2026/6949851",
        "source": "builtin",
        "source_type": "job_board",
        "role_category": "Software Engineering Intern",
        "industry": "HealthTech",
        "salary_info": "",
        "keywords": "python, javascript, react, rest api, sql, postgresql, aws, docker, git, agile",
        "hiring_manager": "",
        "is_active": True,
    },
    {
        "title": "Software Engineering Intern - Summer 2026",
        "company": "Trimble",
        "location": "Westminster, CO / Knoxville, TN / Sunnyvale, CA / Princeton, NJ",
        "description": (
            "Trimble is hiring a Software Engineer Intern for Summer 2026. "
            "Spanning AI, Cloud, Fintech, Professional Services, Software, Analytics."
        ),
        "url": "https://www.builtinsf.com/job/software-engineering-intern-summer-2026/7018468",
        "source": "builtin",
        "source_type": "job_board",
        "role_category": "Software Engineering Intern",
        "industry": "SaaS",
        "salary_info": "",
        "keywords": "python, java, c++, aws, azure, docker, kubernetes, sql, git, agile, ci/cd",
        "hiring_manager": "",
        "is_active": True,
    },
    {
        "title": "Software Engineering Intern (Summer 2026)",
        "company": "ASM",
        "location": "Scottsdale, AZ",
        "description": (
            "ASM is hiring a Software Engineering Intern for Summer 2026. "
            "Work on semiconductor equipment software and control systems."
        ),
        "url": "https://www.asm.com/open-vacancies/software-engineering-intern-summer-2026-4742577101",
        "source": "asm_careers",
        "source_type": "job_board",
        "role_category": "Software Engineering Intern",
        "industry": "SaaS",
        "salary_info": "",
        "keywords": "python, c++, java, linux, git, algorithms, data structures",
        "hiring_manager": "",
        "is_active": True,
    },
    # === SOFTWARE / PRODUCT SECURITY INTERN ===
    {
        "title": "Boeing Summer 2026 Internship - Product Security Analyst Intern",
        "company": "Boeing",
        "location": "Arlington, VA",
        "description": (
            "Boeing Enterprise Product Security Engineering team seeks Product Security Intern Analysts. "
            "10-12 week internship in Product Security/Cyber Security. Assist with security risk assessments, "
            "attack-surface and vulnerability analyses, and security audits. "
            "Requires enrollment in BS/MS in CS, Cybersecurity, or related field, graduation after Aug 2026."
        ),
        "url": "https://jobs.boeing.com/job/arlington/boeing-summer-2026-internship-program-paid-product-security-analyst-intern/185/91426039728",
        "source": "boeing_careers",
        "source_type": "job_board",
        "role_category": "Product Security Intern",
        "industry": "Cybersecurity",
        "salary_info": "",
        "keywords": "vulnerability, penetration testing, compliance, encryption, authentication, owasp, linux, python",
        "hiring_manager": "",
        "is_active": True,
    },
    {
        "title": "Security (Product, Systems, Cyber) Engineering Internship - Summer 2026",
        "company": "Qualcomm",
        "location": "San Diego, CA",
        "description": (
            "Qualcomm Security Engineering Internship for Summer 2026 covering product security, "
            "systems security, and cybersecurity. On-site position in the Software Engineering department."
        ),
        "url": "https://careers.qualcomm.com/careers/job/446707492763-security-product-systems-cyber-engineering-internship-summer-2026-san-diego-california-united-states-of-america",
        "source": "qualcomm_careers",
        "source_type": "job_board",
        "role_category": "Product Security Intern",
        "industry": "Cybersecurity",
        "salary_info": "",
        "keywords": "encryption, authentication, vulnerability, linux, c++, python, owasp, firewall, networking",
        "hiring_manager": "",
        "is_active": True,
    },
    {
        "title": "Summer 2026 Cyber Security Intern",
        "company": "Intuit",
        "location": "Mountain View, CA / San Diego, CA / New York, NY / Atlanta, GA",
        "description": (
            "Intuit Cyber Security Intern for Summer 2026. Requires enrollment in BS/MS in CS, "
            "Cybersecurity, or related field. Graduation Dec 2026 and beyond. "
            "Eligible for cash bonus, equity rewards, and benefits."
        ),
        "url": "https://jobs.intuit.com/job/mountain-view/summer-2026-cyber-security-intern/27595/87369447136",
        "source": "intuit_careers",
        "source_type": "job_board",
        "role_category": "Software Security Intern",
        "industry": "Fintech",
        "salary_info": "",
        "keywords": "python, vulnerability, siem, encryption, authentication, oauth, compliance, owasp, sql, git",
        "hiring_manager": "",
        "is_active": True,
    },
    {
        "title": "Internship, Offensive Security Engineer, Information Security (Summer 2026)",
        "company": "Tesla",
        "location": "Palo Alto, CA",
        "description": (
            "Tesla Offensive Security Engineer Intern for Summer 2026. "
            "Work on penetration testing, vulnerability research, and security tooling. "
            "Minimum 12 weeks, full-time 40 hrs/week, on-site."
        ),
        "url": "https://www.tesla.com/careers/search/job/internship-offensive-security-engineer-summer-2026",
        "source": "tesla_careers",
        "source_type": "job_board",
        "role_category": "Software Security Intern",
        "industry": "Cybersecurity",
        "salary_info": "",
        "keywords": "penetration testing, vulnerability, python, linux, networking, encryption, owasp",
        "hiring_manager": "",
        "is_active": True,
    },
    # === SRE INTERN ===
    {
        "title": "Site Reliability Engineer Intern (Data Infrastructure) - 2026 Summer (BS/MS)",
        "company": "ByteDance / TikTok",
        "location": "Multiple US Locations",
        "description": (
            "ByteDance SRE Intern for Data Infrastructure, Summer 2026. 12-week internship. "
            "Start dates: May-June 2026. Rolling basis applications. "
            "Work on large-scale distributed systems and data infrastructure."
        ),
        "url": "https://joinbytedance.com/search/7535646140345272584",
        "source": "bytedance_careers",
        "source_type": "job_board",
        "role_category": "SRE Intern",
        "industry": "SaaS",
        "salary_info": "$54-$91/hr",
        "keywords": "python, go, linux, docker, kubernetes, monitoring, prometheus, grafana, aws, distributed systems",
        "hiring_manager": "",
        "is_active": True,
    },
    {
        "title": "Site Reliability Engineer Intern (Summer 2026)",
        "company": "Okta",
        "location": "Bellevue, WA",
        "description": (
            "Okta SRE Intern for Summer 2026. Pursue CS degree. "
            "Deploy mission-critical identity systems at scale. "
            "Work on meaningful projects with mentor support."
        ),
        "url": "https://www.okta.com/company/careers/business-technology/site-reliability-engineer-intern-summer-2026-7545798/",
        "source": "okta_careers",
        "source_type": "job_board",
        "role_category": "SRE Intern",
        "industry": "SaaS",
        "salary_info": "",
        "keywords": "python, linux, aws, docker, kubernetes, monitoring, prometheus, grafana, ci/cd, terraform, git",
        "hiring_manager": "",
        "is_active": True,
    },
    {
        "title": "Site Reliability Engineer Intern, Summer 2026",
        "company": "Barracuda Networks",
        "location": "Ann Arbor, MI",
        "description": (
            "Barracuda Networks SRE Intern for Summer 2026: June-August 2026 with potential fall extension. "
            "Maintain and optimize AWS infrastructure (EC2, S3, ECS). "
            "Automate deployments, monitor system health."
        ),
        "url": "https://www.barracuda.com/company/careers",
        "source": "barracuda_careers",
        "source_type": "job_board",
        "role_category": "SRE Intern",
        "industry": "Cybersecurity",
        "salary_info": "",
        "keywords": "aws, ec2, s3, docker, linux, python, monitoring, ci/cd, terraform, git",
        "hiring_manager": "",
        "is_active": True,
    },
    {
        "title": "Internship, Site Reliability Engineer, Applications Engineering (Summer 2026)",
        "company": "Tesla",
        "location": "Fremont, CA / Palo Alto, CA",
        "description": (
            "Tesla SRE Intern for Applications Engineering, Summer 2026. "
            "Minimum 12 weeks, full-time 40 hrs/week, on-site. "
            "Work on reliability and scalability of Tesla's software systems."
        ),
        "url": "https://www.tesla.com/careers/search/job/internship-sre-applications-summer-2026",
        "source": "tesla_careers",
        "source_type": "job_board",
        "role_category": "SRE Intern",
        "industry": "SaaS",
        "salary_info": "",
        "keywords": "python, linux, docker, kubernetes, monitoring, grafana, aws, distributed systems, git",
        "hiring_manager": "",
        "is_active": True,
    },
    # === DATA ENGINEER INTERN ===
    {
        "title": "Data Engineer Internship - 2026 (US)",
        "company": "Amazon",
        "location": "Seattle, WA / Bay Area, CA / DC / Austin, TX / NYC / Minneapolis, MN",
        "description": (
            "Amazon Data Engineer Internship for Summer 2026. Full-time in-office, Monday-Friday. "
            "Build data pipelines at massive scale. "
            "Requires SQL, data transformation, and scripting (Python, Scala)."
        ),
        "url": "https://www.amazon.jobs/en/jobs/3066625/data-engineer-internship-2026-us",
        "source": "amazon_careers",
        "source_type": "job_board",
        "role_category": "Data Engineer Intern",
        "industry": "SaaS",
        "salary_info": "",
        "keywords": "python, scala, sql, aws, redshift, spark, kafka, data pipeline, etl, git",
        "hiring_manager": "",
        "is_active": True,
    },
    {
        "title": "Data Engineering Intern - Summer 2026",
        "company": "Snowflake",
        "location": "Menlo Park, CA",
        "description": (
            "Snowflake Data Engineering Intern for Summer 2026. "
            "Work on the world's leading cloud data platform."
        ),
        "url": "https://careers.snowflake.com/us/en/job/SNCOUS4D3EECA579D242A29DE41B7710A39043EXTERNALENUSB33F19C8E57E4D9F87D9EC2E3E3E3A22/Data-Engineering-Intern-Summer-2026",
        "source": "snowflake_careers",
        "source_type": "job_board",
        "role_category": "Data Engineer Intern",
        "industry": "SaaS",
        "salary_info": "",
        "keywords": "python, sql, snowflake, aws, spark, data pipeline, etl, java, distributed systems, git",
        "hiring_manager": "",
        "is_active": True,
    },
    {
        "title": "Data Engineer Intern, 2026 Summer U.S.",
        "company": "Atlassian",
        "location": "Seattle, WA",
        "description": (
            "Atlassian Data Engineer Intern for Summer 2026. "
            "Work on data infrastructure supporting Jira, Confluence, and more."
        ),
        "url": "https://join.atlassian.com/DPEsummit/jobs/20963?lang=en-us",
        "source": "atlassian_careers",
        "source_type": "job_board",
        "role_category": "Data Engineer Intern",
        "industry": "SaaS",
        "salary_info": "",
        "keywords": "python, sql, aws, spark, kafka, data pipeline, etl, postgresql, git, agile",
        "hiring_manager": "",
        "is_active": True,
    },
    {
        "title": "Data Science Engineer Intern (Summer 2026)",
        "company": "Dropbox",
        "location": "Remote, USA",
        "description": (
            "Dropbox Data Science Engineer Intern for Summer 2026. Remote position. "
            "Learn how modern data platforms and pipelines are designed, built, and operated. "
            "Minimum 12-week internship. Requires Python (pandas, PySpark) and SQL."
        ),
        "url": "https://www.builtinseattle.com/job/data-science-engineer-intern-summer-2026/8178019",
        "source": "builtin",
        "source_type": "job_board",
        "role_category": "Data Engineer Intern",
        "industry": "SaaS",
        "salary_info": "",
        "keywords": "python, sql, pandas, spark, data pipeline, etl, aws, git, agile",
        "hiring_manager": "",
        "is_active": True,
    },
    {
        "title": "Data Engineering Intern, AI & Analytics - Summer 2026",
        "company": "Rivian & VW Group Technology",
        "location": "Multiple Locations",
        "description": (
            "Rivian and VW Group Technology Data Engineering Intern for AI & Analytics, Summer 2026. "
            "Work on cutting-edge data infrastructure for electric vehicles."
        ),
        "url": "https://careers.rivianvw.tech/rivian-vw-group-technology/jobs/27485?lang=en-us",
        "source": "rivian_careers",
        "source_type": "job_board",
        "role_category": "Data Engineer Intern",
        "industry": "SaaS",
        "salary_info": "",
        "keywords": "python, sql, spark, kafka, aws, tensorflow, data pipeline, etl, git",
        "hiring_manager": "",
        "is_active": True,
    },
    {
        "title": "2026 U.S Summer Internship Program: Data Engineer Intern",
        "company": "Takeda Pharmaceutical",
        "location": "Lexington, MA",
        "description": (
            "Takeda Data Engineer Intern supporting Digitalization Initiatives in Biologics Process Development. "
            "10-12 weeks, full-time 40 hrs/week. Two start dates: May 26 or June 15, 2026."
        ),
        "url": "https://jobs.takeda.com/job/lexington/2026-u-s-summer-internship-program-data-engineer-intern/1113/87888184816",
        "source": "takeda_careers",
        "source_type": "job_board",
        "role_category": "Data Engineer Intern",
        "industry": "HealthTech",
        "salary_info": "",
        "keywords": "python, sql, aws, data pipeline, etl, pandas, git",
        "hiring_manager": "",
        "is_active": True,
    },
    # === FINTECH SPECIFIC ===
    {
        "title": "Software Engineer Intern (Summer 2026)",
        "company": "Stripe",
        "location": "San Francisco, CA / Seattle, WA / New York, NY / Remote",
        "description": (
            "Stripe software engineer internship. US interns earn up to $2,375/week. "
            "Available for Summer and Winter. Work on payments infrastructure at global scale."
        ),
        "url": "https://stripe.com/jobs/search?query=intern",
        "source": "stripe_careers",
        "source_type": "job_board",
        "role_category": "Software Engineering Intern",
        "industry": "Fintech",
        "salary_info": "Up to $2,375/week",
        "keywords": "ruby, python, java, go, javascript, react, sql, postgresql, aws, rest api, git, distributed systems",
        "hiring_manager": "",
        "is_active": True,
    },
    {
        "title": "Software Engineering Intern (Summer 2026)",
        "company": "Coinbase",
        "location": "San Francisco, CA / Remote",
        "description": (
            "Coinbase comprehensive internship program with 29 different internship tracks. "
            "Technical internships pay up to $2,400/week. Work on cryptocurrency exchange platform."
        ),
        "url": "https://www.coinbase.com/careers/positions",
        "source": "coinbase_careers",
        "source_type": "job_board",
        "role_category": "Software Engineering Intern",
        "industry": "Fintech",
        "salary_info": "Up to $2,400/week",
        "keywords": "go, python, javascript, react, sql, postgresql, aws, docker, kubernetes, rest api, git",
        "hiring_manager": "",
        "is_active": True,
    },
    {
        "title": "Engineering Intern (Summer 2026)",
        "company": "Block (Square / CashApp)",
        "location": "Seattle, WA / New York, NY / Remote",
        "description": (
            "Block engineering internship across frontend, backend, mobile, and platform engineering. "
            "Up to 16 weeks. New York interns earn up to $51/hour."
        ),
        "url": "https://block.xyz/careers",
        "source": "block_careers",
        "source_type": "job_board",
        "role_category": "Software Engineering Intern",
        "industry": "Fintech",
        "salary_info": "Up to $51/hour",
        "keywords": "java, kotlin, python, javascript, react, sql, aws, docker, kubernetes, rest api, git, microservices",
        "hiring_manager": "",
        "is_active": True,
    },
    # === ADDITIONAL SECURITY ===
    {
        "title": "Cybersecurity Intern (Summer 2026)",
        "company": "CrowdStrike",
        "location": "Austin, TX / Remote",
        "description": (
            "CrowdStrike 12-week paid summer internship program starting May/June 2026. "
            "Work on endpoint security, threat intelligence, and cloud security."
        ),
        "url": "https://www.crowdstrike.com/en-us/careers/university-interns/",
        "source": "crowdstrike_careers",
        "source_type": "job_board",
        "role_category": "Software Security Intern",
        "industry": "Cybersecurity",
        "salary_info": "",
        "keywords": "python, go, linux, aws, vulnerability, siem, monitoring, distributed systems, git",
        "hiring_manager": "",
        "is_active": True,
    },
]
