# resume_parser.py
# =====================================
# PURPOSE: Read a resume PDF and extract
# useful information from it.
#
# CONCEPTS USED:
# - PDF text extraction (PyMuPDF)
# - Text preprocessing (cleaning raw text)
# - Lexicon-based skill extraction (from skills_data.py)
# =====================================

import fitz  # This is PyMuPDF — "fitz" is its import name
import re
from skills_data import extract_skills_from_text, get_flat_skill_list


def extract_text_from_pdf(pdf_file):
    """
    Reads a PDF file and returns all text as a single string.

    SIMPLE EXPLANATION:
    Open each page of the PDF, read the text on it,
    combine all pages into one big string.

    INPUT:  A PDF file (either a file path string OR uploaded file bytes)
    OUTPUT: A single string containing all text from the PDF

    WHY fitz.open()?
    PyMuPDF's main function for opening any PDF document.
    It handles the binary PDF format internally.
    """

    text = ""

    try:
        # Handle both file paths AND Streamlit uploaded files
        # Streamlit gives us bytes, fitz.open needs to know it's a PDF
        if hasattr(pdf_file, 'read'):
            # It's an uploaded file object (from Streamlit)
            pdf_bytes = pdf_file.read()
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        else:
            # It's a file path string
            doc = fitz.open(pdf_file)

        # Loop through every page and extract text
        for page_num in range(len(doc)):
            page = doc[page_num]
            page_text = page.get_text()  # Extract text from this page
            text += page_text + "\n"     # Add to our total text

        doc.close()

    except Exception as e:
        print(f"Error reading PDF: {e}")
        return ""

    return text


def clean_text(text):
    """
    Cleans raw PDF text to make it easier to process.

    WHY DO WE NEED THIS?
    PDF text extraction is messy. You get:
    - Extra blank lines
    - Extra spaces
    - Special characters
    - Inconsistent formatting

    We clean all of this before doing any analysis.

    WHAT WE DO:
    1. Remove special/unusual characters
    2. Remove extra blank lines
    3. Remove extra spaces
    4. Strip leading/trailing whitespace
    """

    # Remove special characters but keep letters, numbers, spaces, basic punctuation
    text = re.sub(r'[^\w\s\.\,\-\@\+\#\/]', ' ', text)

    # Replace multiple spaces with single space
    text = re.sub(r' +', ' ', text)

    # Replace multiple newlines with single newline
    text = re.sub(r'\n+', '\n', text)

    # Strip whitespace from each line
    lines = [line.strip() for line in text.split('\n')]

    # Remove empty lines
    lines = [line for line in lines if line]

    return '\n'.join(lines)


def parse_resume(pdf_file):
    """
    MAIN FUNCTION — This is what the rest of your app will call.

    Takes a PDF resume and returns everything useful about it
    in a clean, structured dictionary.

    INPUT:  PDF file (path or uploaded file)
    OUTPUT: Dictionary with:
            - raw_text:    full cleaned text of resume
            - skills:      skills grouped by category
            - flat_skills: simple list of all skills found
            - skill_count: how many skills found total

    SIMPLE ANALOGY:
    Think of this function as a human recruiter who:
    1. Opens the resume (extract_text_from_pdf)
    2. Reads through it carefully (clean_text)
    3. Highlights all skills they recognize (extract_skills_from_text)
    4. Writes a summary note (returns the dictionary)
    """

    # Step 1: Extract raw text from PDF
    raw_text = extract_text_from_pdf(pdf_file)

    if not raw_text.strip():
        return {
            "error": "Could not extract text from PDF. The PDF may be scanned or image-based.",
            "raw_text": "",
            "skills": {},
            "flat_skills": [],
            "skill_count": 0
        }

    # Step 2: Clean the extracted text
    cleaned_text = clean_text(raw_text)

    # Step 3: Extract skills using your taxonomy
    skills_by_category = extract_skills_from_text(cleaned_text)

    # Step 4: Also get a flat list for easy comparison later
    flat_skills = get_flat_skill_list(skills_by_category)

    # Step 5: Return everything as a structured dictionary
    return {
        "raw_text": cleaned_text,
        "skills": skills_by_category,
        "flat_skills": flat_skills,
        "skill_count": len(flat_skills)
    }

def compute_skill_credibility(resume_text, matched_skills):
    """
    Scores each matched skill by how well it is proven in the resume.
    
    THREE CREDIBILITY LEVELS:
    
    HIGH — skill appears in project/experience WITH numbers or outcomes
    Example: "Built ML model achieving 87% accuracy using scikit-learn"
    
    MEDIUM — skill appears in project/experience but no outcome
    Example: "Worked on ML project using scikit-learn"
    
    LOW — skill only appears in skills section, nowhere else
    Example: Skills: Python, scikit-learn, Docker
    
    WHY THIS MATTERS:
    Recruiters ask about every skill on your resume.
    Low credibility skills are dangerous — they invite questions
    you may not be able to answer well.
    """

    lines = resume_text.lower().split('\n')
    results = []

    # Detect section boundaries
    experience_lines = set()
    project_lines = set()
    skills_section_lines = set()

    current_section = "other"
    for i, line in enumerate(lines):
        line_stripped = line.strip()
        if any(kw in line_stripped for kw in
               ['experience', 'internship', 'work history']):
            current_section = "experience"
        elif any(kw in line_stripped for kw in
                 ['project', 'projects']):
            current_section = "projects"
        elif any(kw in line_stripped for kw in
                 ['skill', 'technical skill', 'technologies']):
            current_section = "skills"

        if current_section == "experience":
            experience_lines.add(i)
        elif current_section == "projects":
            project_lines.add(i)
        elif current_section == "skills":
            skills_section_lines.add(i)

    # Outcome signals — lines with these are HIGH credibility
    outcome_signals = [
        '%', 'accuracy', 'achieved', 'improved', 'reduced',
        'increased', 'built', 'developed', 'deployed', 'designed',
        'implemented', 'created', 'users', 'records', 'dataset',
        'clients', 'automated', 'optimized', 'saved'
    ]

    for skill in matched_skills:
        skill_lower = skill.lower()

        found_in_experience = False
        found_in_projects = False
        found_with_outcome = False
        found_in_skills_only = False

        for i, line in enumerate(lines):
            if skill_lower not in line:
                continue

            if i in experience_lines:
                found_in_experience = True
                if any(sig in line for sig in outcome_signals):
                    found_with_outcome = True

            elif i in project_lines:
                found_in_projects = True
                if any(sig in line for sig in outcome_signals):
                    found_with_outcome = True

            elif i in skills_section_lines:
                found_in_skills_only = True

        # Determine credibility level
        if found_with_outcome:
            level = "High"
            color = "#68d391"
            bars = 5
            warning = None
        elif found_in_experience or found_in_projects:
            level = "Medium"
            color = "#f6ad55"
            bars = 3
            warning = (f"'{skill.title()}' appears in your experience but "
                      f"has no outcome. Add a number or result to strengthen it.")
        elif found_in_skills_only:
            level = "Low"
            color = "#fc8181"
            bars = 1
            warning = (f"'{skill.title()}' is only listed in your skills section "
                      f"with no supporting project or experience. "
                      f"Add context or a recruiter may question it.")
        else:
            level = "Medium"
            color = "#f6ad55"
            bars = 3
            warning = None

        results.append({
            "skill": skill,
            "level": level,
            "color": color,
            "bars": bars,
            "warning": warning
        })

    # Sort: Low first (most urgent), then Medium, then High
    order = {"Low": 0, "Medium": 1, "High": 2}
    results.sort(key=lambda x: order[x["level"]])

    return results