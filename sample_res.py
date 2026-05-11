# create_sample_resume.py
# Run this once to create a realistic sample resume PDF

import fitz
import os

def create_resume():

    doc = fitz.open()
    page = doc.new_page(width=595, height=842)  # A4 size

    resume_content = """ARJUN SHARMA
Final Year B.Tech - Computer Science Engineering
arjun.sharma@email.com | +91 9876543210 | LinkedIn: linkedin.com/in/arjunsharma
GitHub: github.com/arjunsharma | Bengaluru, Karnataka


TECHNICAL SKILLS

Programming Languages: Python, Java, JavaScript, C++
Machine Learning: scikit-learn, pandas, numpy, matplotlib, seaborn
Natural Language Processing: NLP, text classification, sentiment analysis
Databases: MySQL, MongoDB, SQL
Cloud and DevOps: AWS, Docker, Git, GitHub
Web Frameworks: Flask, Streamlit, HTML, CSS
Tools: Jupyter Notebook, VS Code, Google Colab, Postman


EDUCATION

B.Tech Computer Science Engineering
RV College of Engineering, Bengaluru | 2021 - 2025
CGPA: 8.6 / 10.0

XII Standard - CBSE | Sri Chaitanya Junior College | 2021 | 94.2%
X Standard - CBSE | Delhi Public School | 2019 | 96.4%


INTERNSHIP EXPERIENCE

Machine Learning Intern | TechSolutions Pvt Ltd | June 2024 - August 2024
- Built a customer churn prediction model using Python and scikit-learn
- Performed data preprocessing and feature engineering using pandas and numpy
- Achieved 87% accuracy using Random Forest and XGBoost classifiers
- Deployed the model as a REST API using Flask on AWS EC2 instance
- Used Docker to containerize the application for consistent deployment
- Collaborated with a team of 4 engineers using Git and GitHub

Data Science Intern | Analytics Hub | January 2024 - March 2024
- Developed a sentiment analysis pipeline for product reviews using NLP
- Used Python and scikit-learn for text classification tasks
- Built interactive dashboards using Streamlit for business stakeholders
- Worked with MySQL and MongoDB for data storage and retrieval


PROJECTS

Resume Analyzer and Job Matcher | Python, NLP, TF-IDF, Streamlit
- Built an NLP-based system to match resumes with job descriptions
- Implemented TF-IDF vectorization and cosine similarity for scoring
- Extracted skills using custom taxonomy-based information extraction
- Integrated Groq AI API for generating personalized interview questions
- Deployed as a web app using Streamlit

News Article Classifier | Python, scikit-learn, NLP
- Built a multi-class text classifier for categorizing news articles
- Used TF-IDF features with Logistic Regression and SVM models
- Achieved 91% classification accuracy on the test dataset
- Used pandas for data cleaning and matplotlib for visualization

Student Performance Predictor | Python, Machine Learning
- Developed a regression model to predict student exam scores
- Used feature engineering and cross-validation techniques
- Compared Linear Regression, Random Forest, and Gradient Boosting
- Built interactive prediction interface using Streamlit


ACHIEVEMENTS AND CERTIFICATIONS

- Google Machine Learning Crash Course Certificate (2024)
- AWS Cloud Practitioner Essentials Certificate (2024)
- Participated in Smart India Hackathon 2024 - Reached Finals
- Won 2nd place in college-level Data Science competition (2023)
- Published technical blog on Medium: "Getting Started with NLP in Python"


SOFT SKILLS

Communication, Teamwork, Problem Solving, Leadership,
Time Management, Agile, Presentation, Critical Thinking
"""

    # Insert text into PDF
    page.insert_text(
        (40, 40),
        resume_content,
        fontsize=9.5,
        fontname="helv"
    )

    # Save
    os.makedirs("sample_data", exist_ok=True)
    output_path = "sample_data/sample_resume.pdf"
    doc.save(output_path)
    doc.close()

    print(f"✅ Resume created at: {output_path}")
    print("You can now use this in your Streamlit app.")


create_resume()