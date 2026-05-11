# 🚀 AI-Powered Placement Preparation Copilot with Resume Analysis

A smart web application that helps students prepare for placements by analyzing 
their resume against any job description using NLP and AI.

## 🎯 What It Does

- **Resume Analysis** — Uploads and reads PDF resumes using PyMuPDF
- **Job Matching** — Computes match score using TF-IDF vectorization and cosine similarity
- **Skill Gap Analysis** — Identifies matched and missing skills using a custom skills taxonomy
- **Skill Credibility Score** — Rates how well each resume skill is backed by evidence
- **Resume Line Improvements** — AI-suggests rewrites for weak bullet points
- **Interview Simulator** — 5 AI-generated questions with instant feedback and model answers
- **Data Analytics Support** — Covers Power BI, Tableau, EDA, SQL analytics and more

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Frontend | Streamlit |
| PDF Parsing | PyMuPDF (fitz) |
| NLP | spaCy, scikit-learn |
| Matching | TF-IDF + Cosine Similarity |
| AI Questions | Groq API (Llama 3.3) |
| Language | Python 3.11+ |

## 🧠 AI/NLP Concepts Used

- **Lexicon-based Information Extraction** — Custom skills taxonomy
- **TF-IDF Vectorization** — Term Frequency-Inverse Document Frequency
- **Cosine Similarity** — Vector space model for document matching
- **Hybrid Scoring** — Weighted combination of skill match + TF-IDF
- **Prompt Engineering** — Structured JSON output from LLM
- **Set Operations** — Skill gap computation using intersection and difference

## 🚀 How to Run Locally

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/placement-copilot.git
cd placement-copilot

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# Add your API key
# Create a .env file and add:
# GROQ_API_KEY=your_key_here

# Run the app
streamlit run app.py
```

## 📁 Project Structure
placement_copilot/
├── app.py                  # Main Streamlit UI (4-tab structure)
├── resume_parser.py        # PDF extraction + skill credibility
├── matcher.py              # TF-IDF + cosine similarity engine
├── question_generator.py   # Groq AI interview questions + feedback
├── skills_data.py          # Skills taxonomy (NLP lexicon)
├── requirements.txt        # Dependencies
└── .streamlit/
└── config.toml         # Dark theme configuration

## 🌐 Live Demo
👉 https://placement-copilot-kb4h3vobjx5bmvef9mezpc.streamlit.app/

## 👨‍💻 Built By

Final Year B.Tech Student — AI + Cloud Computing Internship Project