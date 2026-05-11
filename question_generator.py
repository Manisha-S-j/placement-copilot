# question_generator.py
# =====================================
# PURPOSE: Generate interview questions for
# BOTH matched skills (strengthen confidence)
# AND missing skills (identify gaps to fill)
#
# API USED: Groq (free tier, no billing needed)
# MODEL: llama-3.3-70b-versatile (powerful, free)
#
# WHY GROQ INSTEAD OF GEMINI?
# Groq offers a genuinely free tier with no billing
# requirements, making it ideal for student projects.
# The underlying Llama 3 model is state-of-the-art
# and produces high quality interview questions.
# =====================================

import os
import json
import re
from dotenv import load_dotenv
from groq import Groq

load_dotenv()


def get_groq_client():
    import streamlit as st

    # Try Streamlit Cloud secrets first, then local .env
    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except Exception:
        from dotenv import load_dotenv
        load_dotenv()
        api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY not found.")

    return Groq(api_key=api_key)


def generate_questions_for_skills(skills, skill_type, job_role):
    """
    Generates interview questions for a list of skills.

    skill_type: "matched" or "missing"
    - matched → depth-testing questions (student knows these)
    - missing → introductory questions (student needs to learn these)
    """

    if not skills:
        return []

    # Limit to 4 skills to keep response fast
    skills_to_use = skills[:4]
    skills_text = ", ".join(skills_to_use)

    # Different prompt tone based on skill type
    if skill_type == "matched":
        context = f"""The candidate ALREADY HAS these skills: {skills_text}
Generate questions that test their DEPTH of understanding.
Questions should help them prepare strong, confident answers."""
    else:
        context = f"""The candidate is MISSING these skills: {skills_text}
Generate beginner-friendly introductory questions.
Questions should help them start learning these topics."""

    prompt = f"""You are a technical interviewer preparing a fresher for a {job_role} interview.

{context}

Generate exactly 2 interview questions per skill.
Mix 1 conceptual and 1 practical question per skill.

Return ONLY valid JSON with no extra text or markdown.

Format:
{{
  "questions": [
    {{
      "skill": "skill name",
      "question": "question text",
      "type": "conceptual or practical",
      "skill_status": "{skill_type}"
    }}
  ]
}}"""

    try:
        client = get_groq_client()

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful technical interviewer. Always respond with valid JSON only."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=1500
        )

        # Extract response text
        response_text = response.choices[0].message.content.strip()

        # Clean markdown fences if present
        response_text = re.sub(r'```json\s*', '', response_text)
        response_text = re.sub(r'```\s*', '', response_text)
        response_text = response_text.strip()

        # Parse JSON
        parsed = json.loads(response_text)
        return parsed.get("questions", [])

    except json.JSONDecodeError:
        print(f"Warning: JSON parse error for {skill_type} skills. Using fallback.")
        return _fallback_questions(skills_to_use, skill_type)

    except Exception as e:
        print(f"Warning: Groq API error for {skill_type} skills: {e}")
        return _fallback_questions(skills_to_use, skill_type)


def generate_all_interview_questions(matched_skills, missing_skills, job_role="Software Engineer"):
    """
    MAIN FUNCTION — Generates questions for BOTH
    matched and missing skills.

    Returns dictionary with:
    - matched_questions: help student prepare strong answers
    - missing_questions: help student learn their gaps
    - total_questions: combined count
    """

    print("  Generating questions for skills you already have...")
    matched_questions = generate_questions_for_skills(
        matched_skills,
        "matched",
        job_role
    )

    print("  Generating questions for missing skills...")
    missing_questions = generate_questions_for_skills(
        missing_skills,
        "missing",
        job_role
    )

    return {
        "matched_questions": matched_questions,
        "missing_questions": missing_questions,
        "total_questions": len(matched_questions) + len(missing_questions)
    }


def _fallback_questions(skills, skill_type):
    """
    Fallback if API fails.
    App never crashes — always returns something useful.
    This is called defensive programming.
    """
    fallback = []
    for skill in skills:
        if skill_type == "matched":
            fallback.append({
                "skill": skill,
                "question": f"Can you explain {skill} in detail with a real-world example?",
                "type": "conceptual",
                "skill_status": "matched"
            })
            fallback.append({
                "skill": skill,
                "question": f"Describe a project where you used {skill} and what challenges you faced.",
                "type": "practical",
                "skill_status": "matched"
            })
        else:
            fallback.append({
                "skill": skill,
                "question": f"What is {skill} and why is it used in software development?",
                "type": "conceptual",
                "skill_status": "missing"
            })
            fallback.append({
                "skill": skill,
                "question": f"How would you begin learning {skill} for a real project?",
                "type": "practical",
                "skill_status": "missing"
            })
    return fallback

# ══════════════════════════════════════════
# NEW FUNCTIONS FOR INTERVIEW SIMULATOR
# ══════════════════════════════════════════

def generate_simulator_questions(matched_skills, missing_skills, job_role):
    """
    Generates 5 interview questions for the simulator.
    
    SELECTION LOGIC:
    - 3 questions from top matched skills (things on resume)
    - 2 questions from top missing skills (stretch questions)
    
    WHY THIS MIX?
    Matched skill questions build confidence.
    Missing skill questions prepare for tough moments.
    Real interviews always have both.
    """

    # Pick most relevant skills
    top_matched = matched_skills[:3]
    top_missing = missing_skills[:2]

    selected_skills = [
        {"skill": s, "type": "matched"} for s in top_matched
    ] + [
        {"skill": s, "type": "missing"} for s in top_missing
    ]

    if not selected_skills:
        return []

    skills_info = "\n".join([
        f"- {s['skill']} (candidate {'has' if s['type'] == 'matched' else 'is learning'} this)"
        for s in selected_skills
    ])

    prompt = f"""You are a technical interviewer for a {job_role} position.

Generate exactly 5 interview questions based on these skills:
{skills_info}

Rules:
- For skills the candidate HAS: ask practical, experience-based questions
- For skills the candidate IS LEARNING: ask conceptual beginner questions
- Questions should feel like a real interview, not a quiz
- Each question should be answerable in 2-3 minutes verbally
- Return ONLY valid JSON, no markdown, no extra text

Format:
{{
  "questions": [
    {{
      "skill": "skill name",
      "question": "full interview question text",
      "skill_status": "matched or missing",
      "what_interviewer_wants": "brief note on what a good answer covers"
    }}
  ]
}}"""

    try:
        client = get_groq_client()
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": "You are a technical interviewer. Return valid JSON only."
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1500
        )

        response_text = response.choices[0].message.content.strip()
        response_text = re.sub(r'```json\s*', '', response_text)
        response_text = re.sub(r'```\s*', '', response_text)

        parsed = json.loads(response_text)
        return parsed.get("questions", [])

    except Exception as e:
        print(f"Simulator question generation error: {e}")
        return _fallback_simulator_questions(selected_skills)


def evaluate_interview_answer(question, answer, skill, job_role):
    """
    Evaluates a student's interview answer and gives structured feedback.
    
    This is the core of the simulator.
    Student types their answer → AI evaluates it → shows what was good,
    what was missing, and how to improve.
    
    Returns structured feedback the UI can display clearly.
    """

    if not answer.strip():
        return {
            "score": 0,
            "what_went_well": [],
            "what_was_missing": ["No answer provided"],
            "improved_answer": f"Please provide an answer about your experience with {skill}.",
            "one_tip": "Always attempt an answer — even a partial answer is better than silence."
        }

    prompt = f"""You are evaluating a fresher's interview answer for a {job_role} position.

Interview Question: "{question}"

Candidate's Answer: "{answer}"

Skill being tested: {skill}

Evaluate this answer and return ONLY valid JSON with no markdown:

{{
  "score": <integer 1-10>,
  "what_went_well": ["point 1", "point 2"],
  "what_was_missing": ["point 1", "point 2"],
  "improved_answer": "A stronger version of their answer in 2-3 sentences",
  "one_tip": "Single most important thing to improve"
}}

Scoring guide:
8-10: Specific, outcome-focused, shows real understanding
5-7:  Decent answer but missing specifics or outcomes
3-4:  Too vague or incomplete
1-2:  Off-topic or very weak"""

    try:
        client = get_groq_client()
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": "You are a fair interview evaluator. Return valid JSON only."
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=800
        )

        response_text = response.choices[0].message.content.strip()
        response_text = re.sub(r'```json\s*', '', response_text)
        response_text = re.sub(r'```\s*', '', response_text)

        return json.loads(response_text)

    except Exception as e:
        print(f"Answer evaluation error: {e}")
        return {
            "score": 5,
            "what_went_well": ["You attempted the question"],
            "what_was_missing": ["Could not evaluate in detail"],
            "improved_answer": "Try to include a specific project, the technology used, and the outcome achieved.",
            "one_tip": "Always mention a real example from your experience."
        }


def generate_resume_line_fixes(resume_text, matched_skills, job_role):
    """
    Finds weak EXPERIENCE and PROJECT bullet points only.
    
    STRICT RULES — never touch:
    - Skills section lines
    - Contact info (email, phone, GitHub, LinkedIn, location)
    - Education section lines
    - Section headers
    - Lines with URLs
    - Lines that are just skill lists (comma-separated short words)
    """

    lines = resume_text.split('\n')
    candidate_lines = []

    # Sections we should NEVER touch
    forbidden_sections = {'skills', 'education', 'contact', 'header'}
    current_section = 'header'

    # Signals that a line is a section header
    section_signals = {
        'experience': 'experience',
        'internship': 'experience',
        'work history': 'experience',
        'project': 'projects',
        'academic project': 'projects',
        'personal project': 'projects',
        'skill': 'skills',
        'technical skill': 'skills',
        'technology': 'skills',
        'education': 'education',
        'academic': 'education',
        'qualification': 'education',
        'certification': 'education',
        'achievement': 'achievements',
        'award': 'achievements',
    }

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        # Detect section change
        lower = stripped.lower()
        for signal, section_name in section_signals.items():
            if signal in lower and len(stripped) < 40:
                current_section = section_name
                break

        # Only consider lines from experience or projects sections
        if current_section not in ('experience', 'projects'):
            continue

        # Skip lines that are clearly not bullet points
        skip_conditions = [
            len(stripped) < 20,           # too short
            len(stripped) > 180,          # too long
            'http' in lower,              # contains URL
            '.com' in lower,              # contains website
            '.in' in lower,               # contains website
            '@' in stripped,              # email address
            lower.count(',') > 4,         # skill list (too many commas)
            stripped[0].isdigit() and len(stripped) < 30,  # date/year line
            any(stripped.startswith(h) for h in [
                'B.Tech', 'B.E', 'M.Tech', 'MBA', 'BCA',
                'XII', 'X ', 'CGPA', 'GPA', '+91', '91-'
            ]),
        ]

        if any(skip_conditions):
            continue

        # Only pick lines that mention a matched skill
        # AND seem weak (no numbers, weak verbs)
        weak_signals = [
            'worked on', 'worked with', 'good knowledge',
            'knowledge of', 'familiar with', 'experience in',
            'understanding of', 'exposure to', 'used', 'using',
            'involved in', 'part of', 'assisted', 'helped'
        ]

        has_skill = any(
            skill.lower() in lower
            for skill in matched_skills
        )
        is_weak = any(signal in lower for signal in weak_signals)
        no_number = not any(char.isdigit() for char in stripped)
        is_bullet = stripped.startswith('-') or stripped.startswith('•')

        if is_bullet and has_skill and (is_weak or no_number):
            candidate_lines.append(stripped)

    # Take max 3 candidates
    candidate_lines = list(dict.fromkeys(candidate_lines))[:3]

    if not candidate_lines:
        return []

    lines_text = "\n".join([
        f"{i+1}. {line}"
        for i, line in enumerate(candidate_lines)
    ])

    prompt = f"""You are a resume coach helping a fresher apply for {job_role}.

These are weak bullet points from their EXPERIENCE or PROJECTS section:
{lines_text}

Rewrite each bullet point to be stronger.
Rules:
- Keep realistic for a fresher/student
- Add specific outcomes, numbers, or impact
- Use strong action verbs: Built, Developed, Designed, Achieved, Improved
- ONE sentence maximum
- Do NOT invent technologies not mentioned in the original
- Return ONLY valid JSON, no markdown

Format:
{{
  "fixes": [
    {{
      "original": "original line here",
      "improved": "improved line here",
      "why": "one sentence: what specifically changed"
    }}
  ]
}}"""

    try:
        client = get_groq_client()
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": "You are a resume expert. Return valid JSON only."
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.4,
            max_tokens=1000
        )

        response_text = response.choices[0].message.content.strip()
        response_text = re.sub(r'```json\s*', '', response_text)
        response_text = re.sub(r'```\s*', '', response_text)

        parsed = json.loads(response_text)
        return parsed.get("fixes", [])

    except Exception as e:
        print(f"Resume fix error: {e}")
        return []

def _fallback_simulator_questions(selected_skills):
    """Fallback if API fails during simulator setup."""
    questions = []
    for item in selected_skills:
        skill = item["skill"]
        if item["type"] == "matched":
            questions.append({
                "skill": skill,
                "question": f"Can you walk me through a project where you used {skill}? What problem did it solve and what was the outcome?",
                "skill_status": "matched",
                "what_interviewer_wants": "Specific project, technology used, problem solved, measurable outcome"
            })
        else:
            questions.append({
                "skill": skill,
                "question": f"What do you understand about {skill} and how do you think it would be useful in this role?",
                "skill_status": "missing",
                "what_interviewer_wants": "Basic conceptual understanding and awareness of use cases"
            })
    return questions