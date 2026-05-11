# matcher.py
# =====================================
# PURPOSE: Compare a resume against a job description
# and calculate how well they match.
#
# CONCEPTS USED:
# - TF-IDF Vectorization (scikit-learn)
# - Cosine Similarity (scikit-learn)
# - Set operations for skill gap analysis
# - Weighted hybrid scoring
# =====================================

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from skills_data import extract_skills_from_text, get_flat_skill_list


def compute_tfidf_score(resume_text, jd_text):
    """
    Calculates how similar resume text and JD text are
    using TF-IDF vectorization and cosine similarity.

    SIMPLE EXPLANATION:
    1. Convert both texts into vectors of numbers (TF-IDF)
    2. Measure the angle between the two vectors (cosine similarity)
    3. Return the similarity as a percentage

    WHY TF-IDF?
    It gives more importance to rare, meaningful words
    and less importance to common words like "the", "and", "is"

    WHY COSINE SIMILARITY?
    It measures direction (topic similarity), not size.
    So a short resume can still match a long JD well
    if they talk about the same topics.

    INPUT:  Two strings (resume text, JD text)
    OUTPUT: Float between 0-100 (match percentage)
    """

    # Edge case: if either text is empty, return 0
    if not resume_text.strip() or not jd_text.strip():
        return 0.0

    # Step 1: Create the TF-IDF Vectorizer
    # stop_words='english' removes common words like "the", "is", "and"
    # ngram_range=(1,2) considers both single words AND two-word phrases
    # Example: "machine learning" is treated as one unit, not two separate words
    vectorizer = TfidfVectorizer(
        stop_words='english',
        ngram_range=(1, 2)
    )

    # Step 2: Fit and transform both texts together
    # "Fit" means: learn the vocabulary from both documents
    # "Transform" means: convert each document into a TF-IDF vector
    tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])

    # Step 3: Calculate cosine similarity
    # tfidf_matrix[0] = resume vector
    # tfidf_matrix[1] = JD vector
    score = cosine_similarity(tfidf_matrix[0], tfidf_matrix[1])[0][0]

    # Convert to percentage and round to 2 decimal places
    return round(float(score) * 100, 2)


def compute_skill_match(resume_text, jd_text):
    """
    Compares skills found in resume vs skills required in JD.

    SIMPLE EXPLANATION:
    Extract skills from both texts.
    Find which JD skills the resume has (matched).
    Find which JD skills the resume is missing (gap).

    This uses SET OPERATIONS:
    - intersection: skills in both resume AND JD
    - difference: skills in JD but NOT in resume

    INPUT:  Resume text string, JD text string
    OUTPUT: Dictionary with matched skills, missing skills, score
    """

    # Extract skills from both texts using your taxonomy
    resume_skills_dict = extract_skills_from_text(resume_text)
    jd_skills_dict = extract_skills_from_text(jd_text)

    # Convert to flat sets for easy comparison
    resume_skills = set(get_flat_skill_list(resume_skills_dict))
    jd_skills = set(get_flat_skill_list(jd_skills_dict))

    # Soft skills should not appear as "missing technical skills"
# They create misleading gaps like "missing: communication, teamwork"
    SOFT_SKILLS_TO_EXCLUDE = {
    "communication", "teamwork", "leadership", "problem solving",
    "critical thinking", "time management", "collaboration",
    "presentation", "project management", "agile", "scrum"
}

    # Set operations
    matched_skills = resume_skills.intersection(jd_skills)
    missing_skills = jd_skills - resume_skills
    extra_skills = resume_skills - jd_skills
    # Exclude soft skills from missing skills to avoid misleading gaps
    missing_skills = missing_skills - SOFT_SKILLS_TO_EXCLUDE  
                  
    # Calculate skill match percentage
    # "What fraction of required JD skills does the resume have?"
    if len(jd_skills) == 0:
        skill_score = 0.0
    else:
        skill_score = (len(matched_skills) / len(jd_skills)) * 100

    return {
        "matched_skills": sorted(list(matched_skills)),
        "missing_skills": sorted(list(missing_skills)),
        "extra_skills": sorted(list(extra_skills)),
        "resume_skill_count": len(resume_skills),
        "jd_skill_count": len(jd_skills),
        "matched_count": len(matched_skills),
        "skill_match_score": round(skill_score, 2)
    }


def compute_final_score(resume_text, jd_text):
    """
    MAIN FUNCTION — Combines all signals into one final match score.

    WHY A HYBRID SCORE?
    No single method is perfect:
    - TF-IDF score: good for overall topic similarity
    - Skill match score: good for exact technical skill matching

    Combining both gives a more reliable result.
    This is called a HYBRID SCORING APPROACH.

    WEIGHTS (your design decision):
    - Skill match: 60% weight (most important — you either have the skill or you don't)
    - TF-IDF:      40% weight (overall context and language similarity)

    You can explain this weighting decision in your viva!

    INPUT:  Resume text, JD text
    OUTPUT: Complete analysis dictionary
    """

    # Get TF-IDF based similarity score
    tfidf_score = compute_tfidf_score(resume_text, jd_text)

    # Get skill-based match analysis
    skill_analysis = compute_skill_match(resume_text, jd_text)
    skill_score = skill_analysis["skill_match_score"]

    # Calculate weighted final score
    # YOUR DESIGN DECISION: skill match matters more than text similarity
    final_score = (skill_score * 0.75) + (tfidf_score * 0.25)
    final_score = round(final_score, 2)

    # Determine match level for display
    if final_score >= 75:
        match_level = "Excellent Match"
        match_emoji = "🟢"
    elif final_score >= 50:
        match_level = "Good Match"
        match_emoji = "🟡"
    elif final_score >= 30:
        match_level = "Partial Match"
        match_emoji = "🟠"
    else:
        match_level = "Low Match"
        match_emoji = "🔴"

    return {
        "final_score": final_score,
        "tfidf_score": tfidf_score,
        "skill_match_score": skill_score,
        "match_level": match_level,
        "match_emoji": match_emoji,
        "matched_skills": skill_analysis["matched_skills"],
        "missing_skills": skill_analysis["missing_skills"],
        "extra_skills": skill_analysis["extra_skills"],
        "matched_count": skill_analysis["matched_count"],
        "jd_skill_count": skill_analysis["jd_skill_count"],
        "resume_skill_count": skill_analysis["resume_skill_count"]
    }