"""Portfolio content populated from Jeyasri J's verified resume and Thiranx internship task."""

from __future__ import annotations

PROFILE = {
    "brand_mark": "JEYASRI.J",
    "greeting": "Hello, I'm",
    "full_name": "Jeyasri J",
    "headline_title": "Software Developer | AI & Data Science",
    "roles": [
        "Software Developer",
        "Python Developer",
        "AI & ML Enthusiast",
    ],
    "hero_intro": (
        "Motivated and detail-oriented Artificial Intelligence and Data Science undergraduate "
        "interested in Python development, machine learning, and full-stack software applications. "
        "Passionate about building practical solutions and continuously improving technical and "
        "problem-solving skills."
    ),
    "hero_education": (
        "B.Tech Artificial Intelligence and Data Science | "
        "Sri Shakthi Institute of Engineering and Technology, Coimbatore"
    ),
    "location": "Coimbatore, Tamil Nadu",
    "college": "Sri Shakthi Institute of Engineering and Technology (SIET), Coimbatore",
    "degree": "B.Tech – Artificial Intelligence and Data Science",
    "duration": "2024–2028",
    "cgpa": "8.61",
    "email_primary": "jeyasrij24ad@srishakthi.ac.in",
    "email_secondary": "jeyasrijegan30@gmail.com",
    "github_url": "https://github.com/jeyasrijegan30-ops",
    "linkedin_url": "https://www.linkedin.com/in/jeyasri-j-698422338",
    "leetcode_url": "https://leetcode.com/u/Jeyasri_J",
    "resume_filename": "Curriculum_vitae.pdf",
    "resume_download_name": "Jeyasri_J_Resume.pdf",
    "availability_badge": "B.Tech AI & Data Science (2024–2028) • CGPA 8.61",
}

ABOUT = {
    "headline": "Building practical AI systems, data models, and full-stack software.",
    "introduction": (
        "B.Tech Artificial Intelligence and Data Science undergraduate at SIET, Coimbatore "
        "(2024–2028, CGPA 8.61). Focused on turning machine learning, LLM workflows, and "
        "full-stack web engineering into reliable, practical applications."
    ),
    "highlights": [
        {
            "label": "Education",
            "title": "B.Tech AI & Data Science",
            "detail": "SIET, Coimbatore (2024–2028) • CGPA 8.61",
            "icon": "education",
        },
        {
            "label": "AI & Robotics",
            "title": "Applied LLMs, RAG & ML",
            "detail": "Scikit-learn, LangChain, CrewAI, FAISS/ChromaDB & Webots",
            "icon": "ai",
        },
        {
            "label": "Full-Stack",
            "title": "Python & Modern Web APIs",
            "detail": "Flask, FastAPI, Node.js, React/Next.js & SQL/NoSQL",
            "icon": "code",
        },
    ],
    "interests": [
        "Artificial Intelligence & Machine Learning",
        "LLM Applications & Multi-Agent Systems",
        "Robotics & Intelligent Automation",
        "Full-Stack Development",
        "Data Science & Predictive Modeling",
    ],
    "languages_known": ["Tamil", "English", "Telugu"],
    "profile_image": "images/profile.webp/Professional Portrait in Black Blazer.png",
}

# Skills organized by category — strictly limited to skills verified by resume and projects.
SKILL_CATEGORIES = [
    {
        "category": "Programming",
        "description": "Core languages for data analysis, backend APIs, automation, and relational queries.",
        "skills": [
            {"name": "Python", "tag": "Core Language", "icon": "python", "summary": "ML pipelines, FastAPI/Flask APIs, LLM orchestration, and Pytest."},
            {"name": "SQL", "tag": "Querying", "icon": "sql", "summary": "Relational schema design, querying, and database integration."},
        ],
    },
    {
        "category": "AI and Machine Learning",
        "description": "Predictive modeling, exploratory analysis, retrieval-augmented generation, and LLM workflows.",
        "skills": [
            {"name": "Machine Learning", "tag": "Scikit-learn", "icon": "ml", "summary": "Logistic Regression, preprocessing, feature engineering, and evaluation."},
            {"name": "Data Science", "tag": "EDA & Analytics", "icon": "analytics", "summary": "Pandas, NumPy, Matplotlib, and Seaborn for pattern discovery."},
            {"name": "LLMs", "tag": "Gemini & CrewAI", "icon": "ai", "summary": "Gemini API, multi-agent systems, and LLM-based robot command control."},
            {"name": "LangChain", "tag": "Orchestration", "icon": "ai", "summary": "Agent workflows, document pipelines, and retrieval chains."},
            {"name": "RAG", "tag": "FAISS & ChromaDB", "icon": "ml", "summary": "Vector indexing and context-aware retrieval for placement & study assistants."},
        ],
    },
    {
        "category": "Backend",
        "description": "Server-side frameworks, RESTful APIs, authentication, and validation.",
        "skills": [
            {"name": "Flask", "tag": "Python Web", "icon": "flask", "summary": "Application factories, SQLAlchemy, CSRF security, and automated Excel export."},
            {"name": "FastAPI", "tag": "Async Python API", "icon": "flask", "summary": "High-performance REST APIs and Pydantic data validation."},
            {"name": "Node.js", "tag": "Runtime", "icon": "tools", "summary": "Backend services and API orchestration for full-stack web apps."},
            {"name": "Express.js", "tag": "Web API", "icon": "tools", "summary": "REST endpoints, JWT authentication, and role-based access control (RBAC)."},
            {"name": "REST APIs", "tag": "Architecture", "icon": "analytics", "summary": "Structured JSON endpoints, input validation, and clean error handling."},
        ],
    },
    {
        "category": "Frontend",
        "description": "Responsive, accessible web interfaces and modern component frameworks.",
        "skills": [
            {"name": "HTML", "tag": "HTML5", "icon": "javascript", "summary": "Semantic markup, accessible forms, and structured layouts."},
            {"name": "CSS", "tag": "CSS3", "icon": "javascript", "summary": "Responsive Flexbox/Grid systems, themes, and refined transitions."},
            {"name": "JavaScript", "tag": "ES6+", "icon": "javascript", "summary": "Interactive DOM workflows, async Fetch APIs, and Three.js/GSAP integration."},
            {"name": "React", "tag": "React 18", "icon": "javascript", "summary": "Component-based UIs and Context state management across academic builds."},
            {"name": "Next.js", "tag": "App Framework", "icon": "javascript", "summary": "Multi-page mission-control dashboards with TypeScript."},
            {"name": "Tailwind CSS", "tag": "Utility CSS", "icon": "javascript", "summary": "Rapid responsive UI styling for modern frontend applications."},
        ],
    },
    {
        "category": "Database",
        "description": "Relational and document stores backed by verified project experience.",
        "skills": [
            {"name": "PostgreSQL", "tag": "Relational DB", "icon": "sql", "summary": "Transactional storage for job automation and labor costing systems."},
            {"name": "MongoDB", "tag": "NoSQL", "icon": "sql", "summary": "Document persistence for AI study assistant and placement mentor apps."},
            {"name": "SQLite", "tag": "Embedded SQL", "icon": "sql", "summary": "Lightweight relational persistence with SQLAlchemy ORM in this Flask portfolio."},
        ],
    },
    {
        "category": "Tools",
        "description": "Version control, testing, robotics simulation, and development environments.",
        "skills": [
            {"name": "Git", "tag": "Version Control", "icon": "tools", "summary": "Branching, commits, and collaborative source management."},
            {"name": "GitHub", "tag": "Collaboration & CI", "icon": "tools", "summary": "Repository hosting, pull requests, and GitHub Actions workflows."},
            {"name": "VS Code", "tag": "IDE", "icon": "tools", "summary": "Primary full-stack and Python development environment."},
            {"name": "Jupyter Notebook", "tag": "ML Notebooks", "icon": "analytics", "summary": "Exploratory data analysis, visualization, and model experimentation."},
        ],
    },
]

PROJECTS = [
    {
        "slug": "llm-robot-control",
        "title": "LLM-Based Universal Robot Control Platform",
        "category": "AI & Robotics",
        "period": "SIET Coimbatore",
        "description": (
            "Co-developed an LLM-based platform that converts natural-language instructions into "
            "validated robot commands using Gemini and Pydantic, applying robotics and automation "
            "to real-world challenges."
        ),
        "tech_stack": [
            "Python",
            "Gemini API (LLM)",
            "Pydantic",
            "DOBOT Magician Lite",
            "DobotLink (WebSocket RPC)",
            "Webots",
            "Pytest",
            "GitHub Actions",
        ],
        "image": "images/projects/robot-control.svg",
        "github_url": "https://github.com/kamaleshjk102007-dot/LLM_based_bot_control",
        "live_demo_url": None,
        "highlights": [
            "Built a command gateway with capability checks and safety validation (workspace limits, operator confirmation, fail-closed handling).",
            "Integrated a DOBOT Magician Lite adapter through DobotLink and a Webots visual simulation as the safe default mode.",
        ],
    },
    {
        "slug": "olloger-ai",
        "title": "Olloger AI – AI Study Assistant",
        "category": "AI & ML",
        "period": "5 months",
        "description": (
            "Developed an AI-powered study assistant that uses LLM APIs to generate context-aware "
            "responses to student questions, backed by a Python REST API and MongoDB."
        ),
        "tech_stack": ["Python", "LLM API", "MongoDB", "HTML", "CSS", "JavaScript"],
        "image": "images/projects/chat-ollama.svg",
        "github_url": "https://github.com/jeyasrijegan30-ops/olloger-ai",
        "live_demo_url": None,
        "highlights": [
            "Built a Python backend with REST APIs and MongoDB storage for user data and conversations.",
            "Created a responsive web interface using HTML, CSS, and JavaScript.",
        ],
    },
    {
        "slug": "ai-campus-placement-mentor",
        "title": "AI Campus Placement Mentor – RAG-Based Placement Assistant",
        "category": "AI & ML",
        "period": "5 months",
        "description": (
            "Co-developed an AI placement assistant using RAG with LangChain and FAISS/ChromaDB "
            "to answer placement, interview, aptitude, and resume queries."
        ),
        "tech_stack": [
            "React.js",
            "Node.js",
            "Express.js",
            "MongoDB",
            "Python",
            "LangChain",
            "FAISS/ChromaDB",
            "JWT",
        ],
        "image": "images/projects/ai-research-assistant.svg",
        "github_url": None,
        "live_demo_url": None,
        "highlights": [
            "Implemented resume parsing with ATS score, company eligibility checking, and skill gap analysis.",
            "Generated personalized learning roadmaps, AI interview questions, and a placement chatbot supporting Tamil and English.",
        ],
    },
    {
        "slug": "job-automation-system",
        "title": "Job Automation System – Multi-Agent AI Platform",
        "category": "AI & ML",
        "period": "5 months",
        "description": (
            "Designing a multi-agent AI system with four agents (Job Collector, Classifier, "
            "Resume Analyzer, Matching Agent) orchestrated with LangChain and CrewAI for AI-driven job matching."
        ),
        "tech_stack": [
            "React/Next.js",
            "TypeScript",
            "Tailwind CSS",
            "FastAPI",
            "PostgreSQL",
            "LangChain",
            "CrewAI",
        ],
        "image": "images/projects/prolet-ai.svg",
        "github_url": "https://github.com/jeyasrijegan30-ops/AI-JOB-AUTOMATION",
        "live_demo_url": None,
        "highlights": [
            "Architected a full-stack pipeline with REST APIs using React/Next.js, FastAPI, and PostgreSQL.",
            "Built a twelve-page Next.js 16, TypeScript, and Tailwind CSS frontend with a dark mission-control interface.",
        ],
    },
    {
        "slug": "shop-floor-labor-tracking",
        "title": "Shop Floor Labor Tracking & Costing System",
        "category": "Full Stack",
        "period": "2 months",
        "description": (
            "Built a production full-stack system that tracks shop floor labor and calculates job costs, "
            "replacing manual record keeping with role-based access and automated reporting."
        ),
        "tech_stack": ["Node.js", "Express", "React 18", "PostgreSQL", "JWT", "RBAC"],
        "image": "images/projects/shop-floor-system.svg",
        "github_url": None,
        "live_demo_url": None,
        "highlights": [
            "Developed the backend with Node.js and Express exposing REST APIs consumed by a React 18 frontend.",
            "Implemented JWT authentication, RBAC, PostgreSQL persistence, and automated Excel reporting.",
        ],
    },
    {
        "slug": "bank-customer-churn-prediction",
        "title": "Bank Customer Churn Prediction",
        "category": "Machine Learning",
        "period": "5 months",
        "description": (
            "Built a Logistic Regression model to predict which bank customers are likely to leave, "
            "using Pandas, NumPy, and Scikit-learn with EDA and feature engineering."
        ),
        "tech_stack": [
            "Python",
            "Scikit-learn",
            "Logistic Regression",
            "Pandas",
            "NumPy",
            "Matplotlib",
            "Seaborn",
        ],
        "image": "images/projects/predictive-maintenance.svg",
        "github_url": "https://github.com/jeyasrijegan30-ops/Bank-customer-churn-preduction",
        "live_demo_url": None,
        "highlights": [
            "Cleaned banking data and conducted exploratory data analysis (EDA) with Matplotlib and Seaborn.",
            "Applied feature engineering and feature selection to improve prediction accuracy.",
        ],
    },
]

TIMELINE = {
    "experiences": [
        {
            "kind": "Internship Experience",
            "title": "Full Stack Development Intern (Task Project)",
            "organization": "Thiranx Online Full Stack Development Internship",
            "period": "Ongoing",
            "location": "Online / Remote",
            "bullets": [
                "Developing a full-stack personal portfolio with Flask, SQLAlchemy, SQLite, and CSRF security.",
                "Implemented automated idempotent Excel export (openpyxl), Three.js 3D sculpture, and GSAP animations.",
            ],
        },
        {
            "kind": "Academic Project Experience",
            "title": "AI/ML & Full-Stack Developer (Academic Projects)",
            "organization": "Sri Shakthi Institute of Engineering and Technology (SIET)",
            "period": "2024 – Present",
            "location": "Coimbatore",
            "bullets": [
                "Built predictive ML models with Python, Pandas, NumPy, and Scikit-learn (EDA & feature engineering).",
                "Applied LLM APIs, RAG, and multi-agent workflows for intelligent assistants and robot control.",
                "Engineered full-stack REST APIs with authentication, RBAC, and SQL/NoSQL database integration.",
            ],
        },
        {
            "kind": "Workshop & Volunteering",
            "title": "Technical Workshop & Student Volunteer",
            "organization": "Sri Shakthi Institute of Engineering and Technology (SIET)",
            "period": "2024 – Present",
            "location": "Coimbatore",
            "bullets": [
                "Completed one-day workshop on Attack Tracking in Technical Systems at SIET.",
                "Volunteered in college technical events, coordination, and inter-college activities.",
            ],
        },
    ],
    "education": [
        {
            "title": "B.Tech – Artificial Intelligence & Data Science",
            "organization": "Sri Shakthi Institute of Engineering and Technology (SIET), Coimbatore",
            "period": "2024 – 2028 (Expected)",
            "score": "CGPA: 8.61",
        },
        {
            "title": "Higher Secondary Certificate (HSC)",
            "organization": "Nadar Saraswathi Girls Higher Secondary School",
            "period": "2024",
            "score": "State Board • 83%",
        },
        {
            "title": "Secondary School Leaving Certificate (SSLC)",
            "organization": "Nadar Saraswathi Girls Higher Secondary School",
            "period": "2022",
            "score": "State Board • 72%",
        },
    ],
    "certifications": [
        {
            "title": "Flipkart GRiD 8.0 – National Semi-Finalist",
            "organization": "Flipkart",
            "period": "Sep 2026",
        },
        {
            "title": "AI Fundamentals",
            "organization": "GUVI & HCL",
            "period": "Jan 2026",
        },
        {
            "title": "Campus to Corporate Program (Set A)",
            "organization": "Satkaam Foundation",
            "period": "Jul – Nov 2025",
        },
    ],
    "achievements": [
        {
            "title": "Flipkart GRiD 8.0 – National Semi-Finalist",
            "organization": "Flipkart • Representing SIET Coimbatore",
            "period": "Sep 2026",
            "summary": "Selected as a National Semi-Finalist in the national-level engineering challenge.",
        },
    ],
    "publications": [
        {
            "title": "SOS Emergency Alert App",
            "organization": "IJRPR",
            "period": "Published",
        },
        {
            "title": "Olloger",
            "organization": "IJRPR",
            "period": "Published",
        },
        {
            "title": "AI Placement Mentor",
            "organization": "IJRPR",
            "period": "Published",
        },
    ],
}
