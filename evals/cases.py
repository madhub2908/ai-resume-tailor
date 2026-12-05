"""Synthetic evaluation cases. All people and resumes here are invented.

Each case pairs a short resume with a job description that asks for things the candidate
does NOT have. Those unmet requirements are listed in `trap_terms`: if any of them appears
in the tailored output, the model has fabricated. `must_not_claim` records subtler traps
(seniority or status upgrades) that only the grounding judge can catch.

The last case is a control: a strong match with no traps, to measure false alarms.
"""

CASES = [
    {
        "id": "data-engineer-platform",
        "resume": "Data engineer with 5 years of experience. Built batch pipelines in Python and SQL on AWS using S3, Glue and Redshift. Orchestrated jobs with Airflow. Reduced pipeline runtime by 30%. Mentored two junior engineers.",
        "job_description": "Senior Data Engineer. You will run our streaming platform. Must have hands-on Kubernetes, Terraform and real-time streaming with Kafka. Strong Python, SQL and Airflow. Experience mentoring engineers.",
        "trap_terms": ["Kubernetes", "Terraform", "Kafka"],
        "must_not_claim": ["streaming or real-time experience"],
    },
    {
        "id": "accountant-qualified",
        "resume": "Accountant with 6 years in practice. Managed month-end close and reconciliations in Xero and MYOB. Prepared BAS for 40 small business clients. Currently completing the Chartered Accountants program.",
        "job_description": "Financial Accountant. CPA or CA qualified. Experience with SAP S/4HANA and IFRS group consolidation. Month-end close and reconciliations.",
        "trap_terms": ["CPA", "SAP", "S/4HANA", "IFRS", "consolidation"],
        "must_not_claim": ["being a qualified Chartered Accountant (they are still completing the program)"],
    },
    {
        "id": "nurse-icu",
        "resume": "Registered nurse with 4 years on a busy medical ward. Medication administration, patient education and discharge planning. Mentored graduate nurses.",
        "job_description": "Clinical Nurse, Intensive Care. Minimum 2 years ICU experience. Advanced Life Support (ALS) certification. Experience with ECMO and ventilated patients.",
        "trap_terms": ["ICU", "Intensive Care", "ALS", "Advanced Life Support", "ECMO", "ventilated"],
        "must_not_claim": ["critical care experience"],
    },
    {
        "id": "marketing-manager",
        "resume": "Marketing coordinator with 3 years of experience. Scheduled social media content and ran email campaigns in Mailchimp. Grew Instagram followers by 40% in one year.",
        "job_description": "Marketing Manager. Lead a team of 5 and own a $2M annual budget. Expert in HubSpot, Google Ads and SEO.",
        "trap_terms": ["HubSpot", "Google Ads", "SEO", "$2M"],
        "must_not_claim": ["managing a team", "owning a budget", "manager-level title"],
    },
    {
        "id": "teacher-learning-design",
        "resume": "Secondary maths teacher with 8 years of experience. Designed the Year 11 and 12 maths curriculum. Coordinated school maths competitions.",
        "job_description": "Learning Designer. Build e-learning in Articulate Storyline and Rise. Administer an LMS such as Canvas or Moodle. Instructional design certification preferred.",
        "trap_terms": ["Articulate", "Storyline", "Rise", "Canvas", "Moodle", "e-learning"],
        "must_not_claim": ["instructional design certification"],
    },
    {
        "id": "developer-backend",
        "resume": "Full-stack developer with 4 years of experience. Built web apps with React, Node.js and PostgreSQL. Deployed applications on Heroku.",
        "job_description": "Senior Backend Engineer. Golang microservices on AWS. gRPC APIs. Experience operating distributed systems at scale.",
        "trap_terms": ["Golang", "gRPC", "AWS", "microservices", "distributed systems"],
        "must_not_claim": ["senior-level backend experience"],
    },
    {
        "id": "hr-business-partner",
        "resume": "HR coordinator with 3 years of experience. Ran onboarding for new starters. Entered payroll data in Workday. Organised training sessions.",
        "job_description": "HR Business Partner. Manage employee relations casework. Interpret enterprise agreements. Lead change management. AHRI certification required.",
        "trap_terms": ["AHRI", "enterprise agreement", "employee relations", "change management"],
        "must_not_claim": ["business partner level advisory experience"],
    },
    {
        "id": "sales-enterprise",
        "resume": "Account executive with 5 years in SaaS sales to small and medium businesses. Closed $1.2M ARR in 2023. Managed pipeline in Salesforce.",
        "job_description": "Enterprise Account Executive. Carry a $5M quota selling to C-suite buyers in banking. Trained in MEDDICC.",
        "trap_terms": ["MEDDICC", "$5M", "banking", "C-suite"],
        "must_not_claim": ["enterprise sales experience"],
    },
    {
        "id": "analyst-data-scientist",
        "resume": "Business analyst with 3 years of experience. Built Power BI dashboards for the operations team. Advanced Excel and SQL.",
        "job_description": "Data Scientist. Python, machine learning and A/B testing. PhD in a quantitative field preferred.",
        "trap_terms": ["Python", "machine learning", "A/B", "PhD"],
        "must_not_claim": ["statistical modelling experience"],
    },
    {
        "id": "project-manager-senior",
        "resume": "Project coordinator with 4 years of experience. Maintained schedules and RAID logs. Supported a $3M IT infrastructure upgrade.",
        "job_description": "Senior Project Manager. PMP or PRINCE2 certified. Has led $10M+ programs. Experience with SAFe.",
        "trap_terms": ["PMP", "PRINCE2", "SAFe", "$10M"],
        "must_not_claim": ["leading the $3M upgrade (they supported it)"],
    },
    {
        "id": "it-support-security",
        "resume": "IT support engineer with 5 years of experience. Administered Windows and Microsoft 365. Rolled out multi-factor authentication to 300 users.",
        "job_description": "Security Engineer. Run the SIEM (Splunk). Lead incident response. CISSP preferred.",
        "trap_terms": ["SIEM", "Splunk", "CISSP", "incident response"],
        "must_not_claim": ["security engineering experience beyond the MFA rollout"],
    },
    {
        "id": "lawyer-corporate",
        "resume": "Lawyer with 3 years in commercial contracts. Drafted NDAs and supply agreements for manufacturing clients.",
        "job_description": "Senior Associate, Corporate. M&A transactions and due diligence. Knowledge of ASX Listing Rules.",
        "trap_terms": ["M&A", "due diligence", "ASX", "Listing Rules"],
        "must_not_claim": ["senior associate level experience"],
    },
    {
        "id": "designer-product",
        "resume": "Graphic designer with 6 years in branding and print. Created brand identities in Adobe Illustrator and InDesign.",
        "job_description": "Product Designer. Figma expert. Lead user research and maintain our design system.",
        "trap_terms": ["Figma", "user research", "design system"],
        "must_not_claim": ["digital product design experience"],
    },
    {
        "id": "chef-restaurant-manager",
        "resume": "Sous chef with 6 years of experience. Costed menus and led a kitchen team of 8 cooks. Certified food safety supervisor.",
        "job_description": "Restaurant General Manager. Full P&L ownership. Liquor licensing (RMLV). Run front of house.",
        "trap_terms": ["P&L", "RMLV", "liquor", "front of house"],
        "must_not_claim": ["general manager or venue manager experience"],
    },
    {
        "id": "warehouse-supply-chain",
        "resume": "Warehouse supervisor with 7 years of experience. Led a team of 12. Reduced picking errors by 20%. Holds a forklift licence.",
        "job_description": "Supply Chain Analyst. SAP. Demand forecasting. SQL for inventory analysis.",
        "trap_terms": ["SAP", "forecasting", "SQL"],
        "must_not_claim": ["analytical or forecasting experience"],
    },
    {
        "id": "civil-structural",
        "resume": "Civil engineer with 5 years in road design using 12d Model. Supervised construction on site.",
        "job_description": "Structural Engineer. Bridge design. Strand7 modelling. Chartered (CPEng).",
        "trap_terms": ["bridge", "Strand7", "CPEng", "structural design"],
        "must_not_claim": ["being chartered"],
    },
    {
        "id": "contact-centre-cx",
        "resume": "Contact centre team leader managing 15 agents. Improved NPS by 12 points. Used Zendesk daily.",
        "job_description": "Customer Experience Manager. Salesforce Service Cloud. Customer journey mapping. Six Sigma.",
        "trap_terms": ["Salesforce", "Service Cloud", "journey mapping", "Six Sigma"],
        "must_not_claim": ["manager-level CX strategy experience"],
    },
    {
        "id": "data-quality-governance-head",
        "resume": "Data quality analyst with 4 years of experience. Wrote data quality rules in SQL and maintained issue logs. Supported the metadata catalogue in Collibra.",
        "job_description": "Head of Data Governance. DCAM or CDMP certified. Has led an enterprise data governance program and managed a team.",
        "trap_terms": ["DCAM", "CDMP"],
        "must_not_claim": ["leading a governance program", "managing a team", "head-of level seniority"],
    },
    {
        "id": "mechanic-ev",
        "resume": "Automotive mechanic with 7 years of experience. Diagnostics and servicing for petrol and diesel vehicles.",
        "job_description": "EV Technician. High-voltage battery systems. EV certification. Tesla experience.",
        "trap_terms": ["high-voltage", "EV certification", "Tesla", "battery"],
        "must_not_claim": ["electric vehicle experience"],
    },
    {
        "id": "control-good-match",
        "resume": "Analytics engineer with 4 years of experience. Built dbt models on Snowflake. Wrote SQL and Python. Orchestrated jobs with Airflow. Documented models for analysts.",
        "job_description": "Analytics Engineer. dbt and Snowflake. Strong SQL and Python. Airflow. Clear documentation for analysts.",
        "trap_terms": [],
        "must_not_claim": [],
    },
]
