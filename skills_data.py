# skills_data.py
# =====================================
# YOUR SKILLS TAXONOMY
# Dictionary-based / Lexicon-based Information Extraction
# Updated: Added data_analytics category for DA roles
# =====================================

SKILLS_TAXONOMY = {

    "programming_languages": [
        "python", "java", "javascript", "typescript", "c", "c++", "c#",
        "r", "go", "rust", "kotlin", "swift", "php", "ruby", "scala",
        "matlab", "bash", "shell", "perl"
    ],

    "web_development": [
        "html", "css", "react", "angular", "vue", "node.js", "nodejs",
        "express", "django", "flask", "fastapi", "spring", "bootstrap",
        "tailwind", "jquery", "next.js", "nextjs", "rest api", "restful",
        "graphql", "webpack"
    ],

    "data_science_ml": [
        "machine learning", "deep learning", "neural networks",
        "natural language processing", "nlp", "computer vision",
        "scikit-learn", "tensorflow", "pytorch", "keras",
        "pandas", "numpy", "matplotlib", "seaborn", "plotly",
        "feature engineering", "model training", "model evaluation",
        "regression", "classification", "clustering", "random forest",
        "xgboost", "svm", "support vector machine", "transfer learning",
        "fine tuning", "transformers", "hugging face", "bert", "gpt",
        "statistical analysis", "scipy"
    ],

    "data_analytics": [
        "data analysis", "exploratory data analysis", "eda",
        "data visualization", "data wrangling", "data cleaning",
        "power bi", "tableau", "looker", "google analytics",
        "excel", "google sheets", "pivot table",
        "hypothesis testing", "a/b testing", "statistics",
        "business intelligence", "bi", "kpi", "dashboard",
        "data storytelling", "insight", "reporting",
        "descriptive analytics", "predictive analytics"
    ],

    "databases": [
        "sql", "mysql", "postgresql", "postgres", "sqlite", "mongodb",
        "firebase", "supabase", "redis", "oracle", "nosql",
        "database design", "orm", "sqlalchemy"
    ],

    "cloud_devops": [
        "aws", "amazon web services", "gcp", "google cloud",
        "azure", "microsoft azure", "docker", "kubernetes",
        "ci/cd", "github actions", "jenkins", "terraform",
        "linux", "unix", "nginx", "apache", "heroku", "render",
        "serverless", "microservices", "devops", "cloud computing"
    ],

    "tools_platforms": [
        "git", "github", "gitlab", "bitbucket", "vs code", "vscode",
        "jupyter", "jupyter notebook", "google colab", "postman",
        "jira", "confluence", "slack", "figma", "streamlit", "gradio"
    ],

    "soft_skills": [
        "communication", "teamwork", "leadership", "problem solving",
        "critical thinking", "time management", "collaboration",
        "presentation", "project management", "agile", "scrum"
    ]
}


def get_all_skills():
    all_skills = []
    for category, skills in SKILLS_TAXONOMY.items():
        all_skills.extend(skills)
    return all_skills


def extract_skills_from_text(text):
    """
    Scans any text and returns skills found, grouped by category.
    Uses lexicon-based information extraction with text normalization.
    """
    import re
    text_lower = text.lower()
    text_lower = re.sub(r'[^\w\s]', ' ', text_lower)
    text_lower = re.sub(r'\s+', ' ', text_lower)

    found_skills = {}

    for category, skills in SKILLS_TAXONOMY.items():
        matched = []
        for skill in skills:
            if f" {skill} " in f" {text_lower} ":
                matched.append(skill)
        if matched:
            found_skills[category] = matched

    # Deduplication: remove short synonym if long form also found
    synonyms_to_remove = {
        "nlp": "natural language processing",
        "ml": "machine learning",
        "dl": "deep learning",
        "gcp": "google cloud",
        "eda": "exploratory data analysis",
        "bi": "business intelligence",
    }

    for category in found_skills:
        for short, long in synonyms_to_remove.items():
            if short in found_skills[category] and long in found_skills[category]:
                found_skills[category].remove(short)

    return found_skills


def get_flat_skill_list(skills_dict):
    flat = []
    for category, skills in skills_dict.items():
        flat.extend(skills)
    return flat
