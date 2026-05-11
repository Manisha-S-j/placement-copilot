# app.py — AI-Powered Placement Preparation Copilot with Resume Analysis
# Clean multi-page structure using st.tabs
# Fixes: duplicate toggle, JS braces, score removed from simulator
# Added: data analytics skills, resume overview, clean navigation

import streamlit as st
from resume_parser import parse_resume, compute_skill_credibility
from matcher import compute_final_score
from question_generator import (
    generate_simulator_questions,
    evaluate_interview_answer,
    generate_resume_line_fixes
)
from skills_data import extract_skills_from_text
import time

st.set_page_config(
    page_title="Placement Preparation Copilot",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ══════════════════════════════════════════
# GLOBAL STYLES
# ══════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Syne:wght@700;800&display=swap');

* { font-family: 'DM Sans', sans-serif; }
h1,h2,h3,.hero-title { font-family: 'Syne', sans-serif; }

#MainMenu, footer, header { visibility: hidden; }

.stApp {
    background: linear-gradient(160deg, #09090f 0%, #0f0c29 50%, #1a0a2e 100%);
    min-height: 100vh;
}

/* ── Inputs ── */
.stTextInput > div > div > input {
    background: #13102b !important;
    border: 1.5px solid #4c1d95 !important;
    border-radius: 10px !important;
    color: #f1f0ff !important;
    font-size: 0.97rem !important;
    padding: 10px 14px !important;
}
.stTextInput > div > div > input::placeholder { color: #4b5563 !important; }
.stTextInput > div > div > input:focus { border-color: #a855f7 !important; }

.stTextArea > div > div > textarea {
    background: #13102b !important;
    border: 1.5px solid #4c1d95 !important;
    border-radius: 10px !important;
    color: #f1f0ff !important;
    font-size: 0.93rem !important;
    padding: 10px 14px !important;
}
.stTextArea > div > div > textarea::placeholder { color: #4b5563 !important; }

.stFileUploader > div {
    background: #13102b !important;
    border: 2px dashed #6d28d9 !important;
    border-radius: 14px !important;
}

label, .stFileUploader label {
    color: #a78bfa !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(90deg, #7c3aed, #c026d3) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    padding: 0.65rem 1.8rem !important;
    transition: opacity 0.2s !important;
}
.stButton > button:hover { opacity: 0.88 !important; }

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(255,255,255,0.03) !important;
    border-radius: 14px !important;
    padding: 5px !important;
    gap: 4px !important;
}
.stTabs [data-baseweb="tab"] {
    color: #6b7280 !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 8px 20px !important;
}
.stTabs [aria-selected="true"] {
    background: rgba(124,58,237,0.25) !important;
    color: #c4b5fd !important;
}

/* ── Progress bar ── */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #7c3aed, #c026d3) !important;
}

/* ── Toggle ── */
.stToggle { color: #a78bfa !important; }

/* ── Custom cards ── */
.hero-title {
    font-size: 3rem; font-weight: 800;
    background: linear-gradient(90deg, #c4b5fd, #f0abfc, #fb923c);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    line-height: 1.15; margin-bottom: 10px;
}
.hero-sub { color: #9ca3af; font-size: 1.05rem; margin-bottom: 6px; }
.hero-tag { color: #4b5563; font-size: 0.88rem; }

.score-box {
    text-align: center; padding: 36px 28px;
    background: rgba(124,58,237,0.06);
    border-radius: 22px;
    border: 1px solid rgba(124,58,237,0.2);
    margin: 16px 0;
}
.big-score { font-size: 5rem; font-weight: 800; line-height: 1; font-family: 'Syne', sans-serif; }
.grade-pill {
    display: inline-block; font-size: 1.1rem; font-weight: 700;
    padding: 7px 24px; border-radius: 50px; margin: 12px 0 8px 0;
}
.verdict-main { font-size: 1.1rem; font-weight: 700; color: #f1f0ff; margin: 8px 0 4px 0; }
.verdict-sub { font-size: 0.88rem; color: #6b7280; }

.stat-card {
    background: rgba(255,255,255,0.03);
    border-radius: 14px; padding: 18px;
    text-align: center;
    border: 1px solid rgba(255,255,255,0.06);
}
.stat-num { font-size: 2rem; font-weight: 800; color: white; font-family: 'Syne', sans-serif; }
.stat-lbl { font-size: 0.78rem; color: #6b7280; margin-top: 4px; }

.sec-hdr {
    font-size: 1.3rem; font-weight: 800; color: white;
    margin: 24px 0 4px 0; font-family: 'Syne', sans-serif;
}
.sec-sub { font-size: 0.85rem; color: #6b7280; margin-bottom: 14px; }
.divider { border: none; height: 1px; background: rgba(255,255,255,0.06); margin: 22px 0; }

.bar-wrap {
    background: rgba(255,255,255,0.03);
    border-radius: 12px; padding: 16px 20px; margin: 6px 0;
    border: 1px solid rgba(255,255,255,0.05);
}
.bar-row { display: flex; justify-content: space-between; margin-bottom: 7px; }
.bar-name { color: #d1d5db; font-weight: 600; font-size: 0.88rem; }
.bar-bg { background: rgba(255,255,255,0.07); border-radius: 6px; height: 8px; }
.bar-fill { height: 8px; border-radius: 6px; }

.chip-g {
    display: inline-block; background: rgba(52,211,153,0.12);
    color: #6ee7b7; border: 1px solid rgba(52,211,153,0.2);
    padding: 4px 12px; border-radius: 18px; margin: 3px; font-size: 0.8rem;
}
.chip-r {
    display: inline-block; background: rgba(239,68,68,0.1);
    color: #fca5a5; border: 1px solid rgba(239,68,68,0.2);
    padding: 4px 12px; border-radius: 18px; margin: 3px; font-size: 0.8rem;
}

.cred-card {
    background: rgba(255,255,255,0.03); border-radius: 12px;
    padding: 14px 18px; margin: 6px 0;
    border: 1px solid rgba(255,255,255,0.06);
}
.cred-dot { width: 11px; height: 11px; border-radius: 50%; display: inline-block; margin: 0 2px; }
.cred-warn {
    color: #fcd34d; font-size: 0.8rem; margin-top: 5px;
    border-left: 2px solid #fcd34d; padding-left: 8px; font-style: italic;
}

.fix-card {
    background: rgba(255,255,255,0.03); border-radius: 12px;
    padding: 18px; margin: 8px 0;
    border: 1px solid rgba(255,255,255,0.06);
}
.fix-before {
    background: rgba(239,68,68,0.08); border: 1px solid rgba(239,68,68,0.18);
    border-radius: 8px; padding: 10px 13px; margin-bottom: 8px;
    color: #fca5a5; font-size: 0.88rem;
}
.fix-after {
    background: rgba(52,211,153,0.08); border: 1px solid rgba(52,211,153,0.18);
    border-radius: 8px; padding: 10px 13px; margin-bottom: 6px;
    color: #6ee7b7; font-size: 0.88rem;
}
.fix-why { color: #6b7280; font-size: 0.8rem; font-style: italic; }

.sim-qbox {
    background: rgba(96,165,250,0.07);
    border: 1px solid rgba(96,165,250,0.2);
    border-radius: 14px; padding: 22px; margin-bottom: 14px;
}
.sim-q-label {
    color: #93c5fd; font-size: 0.75rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 1px; margin-bottom: 8px;
}
.sim-q-text { color: #f1f0ff; font-size: 1rem; font-weight: 600; line-height: 1.65; }
.sim-hint { color: #4b5563; font-size: 0.8rem; margin-top: 8px; font-style: italic; }

.fb-well {
    background: rgba(52,211,153,0.07); border: 1px solid rgba(52,211,153,0.18);
    border-radius: 10px; padding: 13px 15px; margin: 5px 0;
}
.fb-miss {
    background: rgba(239,68,68,0.07); border: 1px solid rgba(239,68,68,0.18);
    border-radius: 10px; padding: 13px 15px; margin: 5px 0;
}
.fb-improve {
    background: rgba(192,38,211,0.07); border: 1px solid rgba(192,38,211,0.2);
    border-radius: 10px; padding: 13px 15px; margin: 5px 0;
}

.tip-card {
    background: rgba(96,165,250,0.07); border: 1px solid rgba(96,165,250,0.18);
    border-radius: 10px; padding: 12px 16px; margin: 6px 0;
    color: #93c5fd; font-size: 0.88rem;
}

.overview-card {
    background: rgba(255,255,255,0.03);
    border-radius: 14px; padding: 18px 22px; margin: 6px 0;
    border: 1px solid rgba(255,255,255,0.06);
}
.overview-label {
    color: #7c3aed; font-size: 0.75rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 1px; margin-bottom: 5px;
}
.overview-value { color: #e5e7eb; font-size: 0.93rem; line-height: 1.6; }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════
defaults = {
    "analysis_done": False,
    "sim_active": False,
    "sim_questions": [],
    "sim_index": 0,
    "sim_feedbacks": [],
    "sim_done": False,
    "voice_enabled": False,
    "resume_data": None,
    "match_result": None,
    "credibility": [],
    "resume_fixes": [],
    "job_role": "",
    "jd_text": "",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ══════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════
def get_grade(score):
    if score >= 80: return "A", "#34d399", "🌟 Excellent Match"
    if score >= 65: return "B", "#fbbf24", "👍 Good Match"
    if score >= 50: return "C", "#fb923c", "📈 Almost There"
    if score >= 35: return "D", "#f87171", "💪 Needs Work"
    return "F", "#f87171", "🔄 Big Gap"

def get_verdict(score, mc):
    if score >= 75: return "You're well prepared!", "Polish your skills and walk in confident."
    if score >= 55: return f"{mc} skill gaps to close.", "Focused prep will get you there."
    if score >= 35: return f"Good base — {mc} gaps to fix.", "Work on the top missing skills first."
    return "Significant gaps.", f"Focus on the top {min(mc,4)} missing skills."

def render_bars(res_dict, jd_dict):
    cats = {
        "programming_languages": ("💻 Programming",    "#a78bfa"),
        "data_science_ml":       ("🤖 ML & Data",      "#60a5fa"),
        "data_analytics":        ("📊 Data Analytics", "#34d399"),
        "databases":             ("🗄️ Databases",       "#4ade80"),
        "cloud_devops":          ("☁️ Cloud & DevOps",  "#f472b6"),
        "web_development":       ("🌐 Web Dev",         "#fb923c"),
        "tools_platforms":       ("🛠️ Tools",           "#c084fc"),
    }
    for cat, (label, color) in cats.items():
        jd_s = set(jd_dict.get(cat, []))
        re_s = set(res_dict.get(cat, []))
        if not jd_s: continue
        pct = int(len(re_s & jd_s) / len(jd_s) * 100)
        st.markdown(f"""
        <div class="bar-wrap">
            <div class="bar-row">
                <span class="bar-name">{label}</span>
                <span style="color:{color};font-weight:700">{pct}%</span>
            </div>
            <div class="bar-bg">
                <div class="bar-fill" style="width:{pct}%;background:linear-gradient(90deg,{color},{color}88)"></div>
            </div>
        </div>""", unsafe_allow_html=True)

def extract_resume_overview(text):
    """Pull basic info sections from resume text for the overview card."""
    lines = text.split('\n')
    overview = {"name": "", "education": [], "experience": [], "total_lines": len(lines)}
    section = "header"
    for line in lines:
        line = line.strip()
        if not line: continue
        lo = line.lower()
        if any(k in lo for k in ['education','b.tech','b.e','mba','bca','bachelor']):
            section = "education"
        elif any(k in lo for k in ['experience','internship','work']):
            section = "experience"
        if section == "header" and not overview["name"] and len(line) < 40 and line[0].isupper():
            overview["name"] = line
        elif section == "education" and len(line) > 10:
            overview["education"].append(line)
        elif section == "experience" and len(line) > 10:
            overview["experience"].append(line)
    return overview


# ══════════════════════════════════════════
# LANDING HERO
# ══════════════════════════════════════════
st.markdown("""
<div style="padding:50px 20px 30px 20px; text-align:center">
    <div class="hero-title">AI-Powered Placement<br>Preparation Copilot</div>
    <div class="hero-sub">Resume Analysis · Job Match · Interview Practice</div>
    <div class="hero-tag">Built for CS, IT, Data Analytics & all engineering students</div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════
# MAIN TABS
# ══════════════════════════════════════════
tab1, tab2, tab3, tab4 = st.tabs([
    "🏠 Analyse Resume",
    "📊 Full Report",
    "🎤 Interview Simulator",
    "💡 Resume Tips"
])


# ════════════════════════════════════════════════════
# TAB 1 — UPLOAD + ANALYSE
# ════════════════════════════════════════════════════
with tab1:
    st.markdown('<div class="sec-hdr">Upload & Analyse</div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-sub">Upload your resume and paste a job description to get your match score instantly.</div>', unsafe_allow_html=True)

    c1, sp, c2 = st.columns([5, 1, 5])
    with c1:
        st.markdown('<p style="color:#a78bfa;font-weight:700;margin-bottom:4px;">📄 Your Resume (PDF)</p>', unsafe_allow_html=True)
        uploaded_file = st.file_uploader("PDF", type=["pdf"], label_visibility="collapsed")
        if uploaded_file:
            st.markdown(f'<p style="color:#34d399;font-size:0.85rem;">✅ {uploaded_file.name}</p>', unsafe_allow_html=True)

    with c2:
        st.markdown('<p style="color:#a78bfa;font-weight:700;margin-bottom:4px;">💼 Job Description</p>', unsafe_allow_html=True)
        job_role = st.text_input("Role", placeholder="e.g. Data Analyst, ML Engineer...", label_visibility="collapsed")
        jd_text  = st.text_area("JD",   height=140, placeholder="Paste the full job description here...", label_visibility="collapsed")

    st.markdown("<br>", unsafe_allow_html=True)
    go_btn = st.button("🚀  Analyse My Resume", type="primary", use_container_width=True)

    if go_btn:
        if not uploaded_file:
            st.error("⚠️ Please upload your resume PDF.")
            st.stop()
        if not jd_text.strip():
            st.error("⚠️ Please paste a job description.")
            st.stop()

        role = job_role.strip() or "Software Engineer"
        prog = st.progress(0)
        msg  = st.empty()

        msg.markdown('<p style="color:#9ca3af;text-align:center">📖 Reading resume...</p>', unsafe_allow_html=True)
        resume_data = parse_resume(uploaded_file)
        prog.progress(20); time.sleep(0.2)

        if "error" in resume_data:
            st.error(resume_data["error"]); st.stop()

        msg.markdown('<p style="color:#9ca3af;text-align:center">🔍 Matching with JD...</p>', unsafe_allow_html=True)
        match_result = compute_final_score(resume_data["raw_text"], jd_text)
        prog.progress(45); time.sleep(0.2)

        msg.markdown('<p style="color:#9ca3af;text-align:center">🔬 Checking skill credibility...</p>', unsafe_allow_html=True)
        credibility = compute_skill_credibility(resume_data["raw_text"], match_result["matched_skills"])
        prog.progress(65); time.sleep(0.2)

        msg.markdown('<p style="color:#9ca3af;text-align:center">✍️ Finding resume improvements...</p>', unsafe_allow_html=True)
        resume_fixes = generate_resume_line_fixes(resume_data["raw_text"], match_result["matched_skills"], role)
        prog.progress(80); time.sleep(0.2)

        msg.markdown('<p style="color:#9ca3af;text-align:center">🤖 Preparing interview questions...</p>', unsafe_allow_html=True)
        sim_qs = generate_simulator_questions(match_result["matched_skills"], match_result["missing_skills"], role)
        prog.progress(100); time.sleep(0.15)

        prog.empty(); msg.empty()

        # Save to session
        st.session_state.analysis_done = True
        st.session_state.resume_data   = resume_data
        st.session_state.match_result  = match_result
        st.session_state.credibility   = credibility
        st.session_state.resume_fixes  = resume_fixes
        st.session_state.sim_questions = sim_qs
        st.session_state.job_role      = role
        st.session_state.jd_text       = jd_text
        st.session_state.sim_index     = 0
        st.session_state.sim_feedbacks = []
        st.session_state.sim_done      = False
        st.session_state.sim_active    = False

        st.success("✅ Analysis complete! Go to the **Full Report** tab to see your results.")

    # Show score preview on this tab if done
    if st.session_state.analysis_done:
        mr = st.session_state.match_result
        score = mr["final_score"]
        grade, gc, gl = get_grade(score)
        vm, vs = get_verdict(score, len(mr["missing_skills"]))

        st.markdown('<hr class="divider">', unsafe_allow_html=True)
        _, mid, _ = st.columns([2, 3, 2])
        with mid:
            st.markdown(f"""
            <div class="score-box">
                <div style="color:#4b5563;font-size:0.75rem;text-transform:uppercase;letter-spacing:2px;margin-bottom:8px">Match Score</div>
                <div class="big-score" style="color:{gc}">{score}%</div>
                <div class="grade-pill" style="background:{gc}18;color:{gc};border:1.5px solid {gc}33">
                    Grade {grade} — {gl}
                </div>
                <div class="verdict-main">{vm}</div>
                <div class="verdict-sub">{vs}</div>
            </div>""", unsafe_allow_html=True)

        s1,s2,s3,s4 = st.columns(4)
        for col, num, lbl in [
            (s1, st.session_state.resume_data['skill_count'], "Skills on Resume"),
            (s2, mr['matched_count'],                         "Skills Matched"),
            (s3, len(mr['missing_skills']),                   "Skills to Address"),
            (s4, len(st.session_state.sim_questions),         "Interview Qs Ready"),
        ]:
            with col:
                st.markdown(f'<div class="stat-card"><div class="stat-num">{num}</div><div class="stat-lbl">{lbl}</div></div>', unsafe_allow_html=True)

        st.markdown('<p style="color:#6b7280;text-align:center;font-size:0.85rem;margin-top:16px;">👆 Switch to the <strong style="color:#a78bfa">Full Report</strong> tab for detailed breakdown, credibility score, and resume fixes.</p>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════
# TAB 2 — FULL REPORT
# ════════════════════════════════════════════════════
with tab2:
    if not st.session_state.analysis_done:
        st.markdown('<div style="text-align:center;padding:60px 0;color:#4b5563;">Run an analysis in the <strong style="color:#a78bfa">Analyse Resume</strong> tab first.</div>', unsafe_allow_html=True)
    else:
        mr   = st.session_state.match_result
        rd   = st.session_state.resume_data
        cred = st.session_state.credibility
        fixes= st.session_state.resume_fixes

        # ── Resume Overview ──
        st.markdown('<div class="sec-hdr">📋 Resume Overview</div>', unsafe_allow_html=True)
        ov = extract_resume_overview(rd["raw_text"])
        ov1, ov2, ov3 = st.columns(3)
        with ov1:
            st.markdown(f"""
            <div class="overview-card">
                <div class="overview-label">Candidate</div>
                <div class="overview-value">{ov['name'] or 'Not detected'}</div>
            </div>""", unsafe_allow_html=True)
        with ov2:
            edu = ov['education'][:2]
            st.markdown(f"""
            <div class="overview-card">
                <div class="overview-label">Education</div>
                <div class="overview-value">{'<br>'.join(edu) if edu else 'Not detected'}</div>
            </div>""", unsafe_allow_html=True)
        with ov3:
            exp = ov['experience'][:2]
            st.markdown(f"""
            <div class="overview-card">
                <div class="overview-label">Experience Highlights</div>
                <div class="overview-value">{'<br>'.join(exp) if exp else 'Not detected'}</div>
            </div>""", unsafe_allow_html=True)

        # ── Skills Coverage ──
        st.markdown('<hr class="divider">', unsafe_allow_html=True)
        st.markdown('<div class="sec-hdr">📊 Skills Coverage by Category</div>', unsafe_allow_html=True)
        st.markdown('<div class="sec-sub">How well your resume covers each skill area required by the JD.</div>', unsafe_allow_html=True)
        render_bars(
            extract_skills_from_text(rd["raw_text"]),
            extract_skills_from_text(st.session_state.jd_text)
        )

        # ── Skill Breakdown ──
        st.markdown('<hr class="divider">', unsafe_allow_html=True)
        st.markdown('<div class="sec-hdr">🛠️ Skill Breakdown</div>', unsafe_allow_html=True)
        sk1, sk2 = st.columns(2)
        with sk1:
            st.markdown('<p style="color:#34d399;font-weight:700;margin-bottom:8px;">✅ Skills You Have</p>', unsafe_allow_html=True)
            if mr["matched_skills"]:
                st.markdown("".join(f'<span class="chip-g">✓ {s}</span>' for s in mr["matched_skills"]), unsafe_allow_html=True)
            else:
                st.markdown('<p style="color:#4b5563">No matching skills found.</p>', unsafe_allow_html=True)
        with sk2:
            st.markdown('<p style="color:#f87171;font-weight:700;margin-bottom:8px;">❌ Skills to Add / Learn</p>', unsafe_allow_html=True)
            if mr["missing_skills"]:
                st.markdown("".join(f'<span class="chip-r">✗ {s}</span>' for s in mr["missing_skills"]), unsafe_allow_html=True)
            else:
                st.markdown('<p style="color:#34d399">🎉 You have all required skills!</p>', unsafe_allow_html=True)

        if mr.get("extra_skills"):
            with st.expander("💡 Bonus skills you have (not required by this JD)"):
                st.markdown("".join(f'<span class="chip-g">+ {s}</span>' for s in mr["extra_skills"]), unsafe_allow_html=True)

        # ── Skill Credibility ──
        st.markdown('<hr class="divider">', unsafe_allow_html=True)
        st.markdown('<div class="sec-hdr">🔍 Skill Credibility Score</div>', unsafe_allow_html=True)
        st.markdown('<div class="sec-sub">Every skill on your resume is a question in an interview. Here\'s how well each is backed by evidence.</div>', unsafe_allow_html=True)

        has_warnings = False
        for item in cred:
            filled = "".join(f'<span class="cred-dot" style="background:{item["color"]}"></span>' for _ in range(item["bars"]))
            empty  = "".join(f'<span class="cred-dot" style="background:rgba(255,255,255,0.08)"></span>' for _ in range(5 - item["bars"]))
            warn   = f'<div class="cred-warn">⚠️ {item["warning"]}</div>' if item["warning"] else ""
            st.markdown(f"""
            <div class="cred-card">
                <div style="display:flex;align-items:center;gap:12px;">
                    <span style="color:#e5e7eb;font-weight:700;min-width:130px;font-size:0.92rem">{item['skill'].title()}</span>
                    <span>{filled}{empty}</span>
                    <span style="color:{item['color']};font-size:0.8rem;font-weight:700">{item['level']}</span>
                </div>
                {warn}
            </div>""", unsafe_allow_html=True)
            if item["warning"]: has_warnings = True

        if not has_warnings:
            st.markdown('<div class="tip-card">✅ Strong credibility across all skills. Good supporting evidence in your resume.</div>', unsafe_allow_html=True)

        # ── Resume Line Fixes ──
        st.markdown('<hr class="divider">', unsafe_allow_html=True)
        st.markdown('<div class="sec-hdr">✍️ Resume Line Improvements</div>', unsafe_allow_html=True)
        st.markdown('<div class="sec-sub">AI-suggested rewrites of weak bullet points. Copy and use directly.</div>', unsafe_allow_html=True)

        if fixes:
            for fix in fixes:
                st.markdown(f"""
                <div class="fix-card">
                    <div style="color:#6b7280;font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:6px">Before</div>
                    <div class="fix-before">❌ {fix['original']}</div>
                    <div style="color:#6b7280;font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:6px">After</div>
                    <div class="fix-after">✅ {fix['improved']}</div>
                    <div class="fix-why">💡 {fix['why']}</div>
                </div>""", unsafe_allow_html=True)
        else:
            st.markdown('<div class="tip-card">💡 No weak bullet points detected. Focus on adding numbers and outcomes to existing lines.</div>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════
# TAB 3 — INTERVIEW SIMULATOR
# ════════════════════════════════════════════════════
with tab3:
    if not st.session_state.analysis_done:
        st.markdown('<div style="text-align:center;padding:60px 0;color:#4b5563;">Run an analysis in the <strong style="color:#a78bfa">Analyse Resume</strong> tab first.</div>', unsafe_allow_html=True)

    elif st.session_state.sim_done:
        # ── FINAL SUMMARY (no scores, just tips) ──
        feedbacks = st.session_state.sim_feedbacks
        st.markdown('<div class="sec-hdr" style="text-align:center">🏆 Interview Practice Complete</div>', unsafe_allow_html=True)
        st.markdown(f'<div style="text-align:center;color:#6b7280;margin-bottom:24px">You answered {len(feedbacks)} questions for <strong style="color:#c4b5fd">{st.session_state.job_role}</strong></div>', unsafe_allow_html=True)

        for i, item in enumerate(feedbacks):
            fb = item["feedback"]
            skipped = item.get("skipped", False)
            st.markdown(f"""
            <div class="cred-card" style="margin:8px 0">
                <div style="color:#a78bfa;font-weight:700;margin-bottom:4px">Q{i+1}: {item['skill'].title()}</div>
                <div style="color:#6b7280;font-size:0.83rem;margin-bottom:8px">{item['question'][:90]}...</div>
                {"<div style='color:#fca5a5;font-size:0.82rem'>⏭ Skipped</div>" if skipped else ""}
                {f'<div class="tip-card" style="margin-top:6px">🎯 {fb.get("one_tip","Practice this skill.")}</div>' if not skipped else ""}
            </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        _, bc, _ = st.columns([2,3,2])
        with bc:
            if st.button("🔄  Practice Again", use_container_width=True):
                st.session_state.sim_index     = 0
                st.session_state.sim_feedbacks = []
                st.session_state.sim_done      = False
                st.rerun()

    elif not st.session_state.sim_active:
        # ── START SCREEN ──
        st.markdown("""
        <div style="text-align:center;padding:30px 0 20px 0">
            <div class="sec-hdr">🎤 Interview Simulator</div>
            <div style="color:#6b7280;margin-top:6px;font-size:0.93rem">
                5 questions based on your resume and the job description.<br>
                Type your answer. Get instant AI feedback and a model answer.
            </div>
        </div>""", unsafe_allow_html=True)

        # Voice toggle — single, clean
        v_col, _ = st.columns([3, 7])
        with v_col:
            voice_on = st.toggle(
                "🔊 Read questions aloud",
                value=st.session_state.voice_enabled,
                key="voice_toggle_start"
            )
            st.session_state.voice_enabled = voice_on

        st.markdown("<br>", unsafe_allow_html=True)
        _, bc, _ = st.columns([2,3,2])
        with bc:
            if st.button("🎤  Start Interview", type="primary", use_container_width=True):
                st.session_state.sim_active    = True
                st.session_state.sim_index     = 0
                st.session_state.sim_feedbacks = []
                st.session_state.sim_done      = False
                st.rerun()

    else:
        # ── ACTIVE SIMULATOR ──
        questions = st.session_state.sim_questions
        idx       = st.session_state.sim_index
        total     = len(questions)

        if not questions:
            st.error("No questions loaded. Please re-run the analysis.")
            st.session_state.sim_active = False
            st.rerun()

        st.markdown(f"""
        <div style="text-align:center;padding:16px 0 10px 0">
            <div style="color:#7c3aed;font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:2px">Interview Simulator</div>
            <div style="font-size:1.4rem;font-weight:800;color:white;margin:5px 0;font-family:'Syne',sans-serif">Question {min(idx+1,total)} of {total}</div>
        </div>""", unsafe_allow_html=True)

        st.progress(idx / total)

        already_answered = idx < len(st.session_state.sim_feedbacks)

        if not already_answered:
            # ── SHOW QUESTION ──
            current_q = questions[idx]
            s_label = "From your resume" if current_q.get("skill_status") == "matched" else "Stretch question"
            s_color = "#34d399" if current_q.get("skill_status") == "matched" else "#fbbf24"

            st.markdown(f"""
            <div class="sim-qbox">
                <div style="display:flex;gap:8px;margin-bottom:12px;flex-wrap:wrap">
                    <span style="background:rgba(96,165,250,0.15);color:#93c5fd;padding:3px 11px;border-radius:8px;font-size:0.75rem;font-weight:700">📌 {current_q['skill'].title()}</span>
                    <span style="background:{s_color}18;color:{s_color};padding:3px 11px;border-radius:8px;font-size:0.75rem;font-weight:700">{s_label}</span>
                </div>
                <div class="sim-q-label">🎤 Interviewer asks:</div>
                <div class="sim-q-text">{current_q['question']}</div>
                <div class="sim-hint">💭 Tip: mention a specific project, technology used, and the outcome.</div>
            </div>""", unsafe_allow_html=True)

            # ── VOICE — clean, no visible braces ──
            if st.session_state.voice_enabled:
                safe_q = (current_q['question']
                          .replace("'", " ").replace('"', " ")
                          .replace('\n', ' ').replace('\\', ' '))
                st.components.v1.html(f"""
                <script>
                (function() {{
                    if (!window.speechSynthesis) return;
                    window.speechSynthesis.cancel();
                    function speak() {{
                        var u = new SpeechSynthesisUtterance("{safe_q}");
                        u.rate = 0.88; u.pitch = 1.0; u.lang = "en-US";
                        var vs = window.speechSynthesis.getVoices();
                        var pref = vs.find(function(v){{ return v.lang==="en-US"; }});
                        if (pref) u.voice = pref;
                        window.speechSynthesis.speak(u);
                    }}
                    if (window.speechSynthesis.getVoices().length === 0) {{
                        window.speechSynthesis.onvoiceschanged = speak;
                    }} else {{
                        setTimeout(speak, 500);
                    }}
                }})();
                </script>
                """, height=0)
                st.markdown('<p style="color:#4b5563;font-size:0.78rem">🔊 Reading aloud...</p>', unsafe_allow_html=True)

            st.markdown('<p style="color:#a78bfa;font-weight:700;margin-bottom:4px;margin-top:12px">📝 Your Answer:</p>', unsafe_allow_html=True)
            user_answer = st.text_area(
                "ans", height=130,
                placeholder="Type your answer as you would speak it in a real interview...",
                label_visibility="collapsed",
                key=f"ans_{idx}"
            )

            ac, bc = st.columns([3, 1])
            with ac:
                sub_btn = st.button("Submit Answer →", type="primary", use_container_width=True, key=f"sub_{idx}")
            with bc:
                skp_btn = st.button("Skip ⏭", use_container_width=True, key=f"skp_{idx}")

            if sub_btn or skp_btn:
                ans = user_answer.strip() if sub_btn else ""
                with st.spinner("🤖 Generating feedback..."):
                    fb = evaluate_interview_answer(current_q["question"], ans, current_q["skill"], st.session_state.job_role)
                st.session_state.sim_feedbacks.append({
                    "question": current_q["question"],
                    "skill":    current_q["skill"],
                    "answer":   ans,
                    "feedback": fb,
                    "skipped":  skp_btn
                })
                st.rerun()

        else:
            # ── SHOW FEEDBACK ──
            item = st.session_state.sim_feedbacks[idx]
            fb   = item["feedback"]

            # Question recap
            st.markdown(f"""
            <div class="sim-qbox" style="opacity:0.7">
                <div class="sim-q-label">🎤 Question was:</div>
                <div class="sim-q-text" style="font-size:0.95rem">{item['question']}</div>
            </div>""", unsafe_allow_html=True)

            # Your answer
            if item["answer"]:
                st.markdown(f"""
                <div style="background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.07);border-radius:11px;padding:13px 16px;margin-bottom:12px">
                    <div style="color:#6b7280;font-size:0.72rem;font-weight:700;text-transform:uppercase;margin-bottom:5px">Your Answer</div>
                    <div style="color:#e5e7eb;font-size:0.9rem;line-height:1.6">{item['answer']}</div>
                </div>""", unsafe_allow_html=True)
            else:
                st.markdown('<div style="background:rgba(239,68,68,0.08);border:1px solid rgba(239,68,68,0.18);border-radius:10px;padding:11px 15px;margin-bottom:12px;color:#fca5a5">⏭ Skipped</div>', unsafe_allow_html=True)

            # Feedback sections — NO score number shown
            if fb.get("what_went_well"):
                pts = "".join(f'<div style="color:#6ee7b7;margin:3px 0">✓ {p}</div>' for p in fb["what_went_well"])
                st.markdown(f'<div class="fb-well"><strong style="color:#34d399">What went well</strong><div style="margin-top:5px">{pts}</div></div>', unsafe_allow_html=True)

            if fb.get("what_was_missing"):
                pts = "".join(f'<div style="color:#fca5a5;margin:3px 0">✗ {p}</div>' for p in fb["what_was_missing"])
                st.markdown(f'<div class="fb-miss"><strong style="color:#f87171">What was missing</strong><div style="margin-top:5px">{pts}</div></div>', unsafe_allow_html=True)

            if fb.get("improved_answer"):
                st.markdown(f'<div class="fb-improve"><strong style="color:#e879f9">💡 Stronger version:</strong><div style="color:#f0e6ff;margin-top:5px;font-size:0.9rem;line-height:1.6">{fb["improved_answer"]}</div></div>', unsafe_allow_html=True)

            if fb.get("one_tip"):
                st.markdown(f'<div class="tip-card" style="margin-top:8px">🎯 <strong>Key tip:</strong> {fb["one_tip"]}</div>', unsafe_allow_html=True)

            # Next button
            st.markdown("<br>", unsafe_allow_html=True)
            is_last   = (idx + 1 >= total)
            next_lbl  = "See Summary 🏆" if is_last else f"Next Question → ({idx+2}/{total})"

            if st.button(next_lbl, type="primary", use_container_width=True, key=f"nxt_{idx}"):
                if is_last:
                    st.session_state.sim_done = True
                else:
                    st.session_state.sim_index += 1
                st.rerun()


# ════════════════════════════════════════════════════
# TAB 4 — RESUME TIPS
# ════════════════════════════════════════════════════
with tab4:
    st.markdown('<div class="sec-hdr">💡 Resume Tips</div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-sub">Practical tips to improve your resume for technical and data analytics roles.</div>', unsafe_allow_html=True)

    tips_general = [
        "Mirror exact keywords from the job description — many companies use ATS (Applicant Tracking Systems) that filter resumes automatically before a human reads them.",
        "Quantify everything: accuracy %, dataset size, team size, time saved. Numbers make you stand out. 'Achieved 87% accuracy on 50,000 records' beats 'built an ML model'.",
        "Add a 'Currently Learning' section if you're missing key skills — it shows initiative and honesty.",
        "Tailor your resume summary for each application. One generic summary fits no job perfectly.",
        "Use strong action verbs: Built, Developed, Designed, Achieved, Improved, Automated, Deployed — not 'worked on' or 'was involved in'.",
    ]

    # tips_da = [
    #     "For Data Analytics roles: highlight EDA (Exploratory Data Analysis) projects with tools like pandas, matplotlib, seaborn, or Tableau.",
    #     "SQL proficiency is the #1 skill in data analytics JDs — mention specific queries (joins, aggregations, window functions) in your project descriptions.",
    #     "Add any dashboard or visualization projects — Power BI, Tableau, Looker, or even matplotlib dashboards count.",
    #     "Statistical knowledge matters in analytics: mention hypothesis testing, A/B testing, correlation analysis if you've done them.",
    #     "Excel/Google Sheets with pivot tables and VLOOKUP is still expected in many analytics roles — don't overlook it.",
    # ]

    st.markdown('<div style="color:#a78bfa;font-weight:700;margin:16px 0 8px 0">📌 General Resume Tips</div>', unsafe_allow_html=True)
    for tip in tips_general:
        st.markdown(f'<div class="tip-card">💡 {tip}</div>', unsafe_allow_html=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    # st.markdown('<div style="color:#34d399;font-weight:700;margin:16px 0 8px 0">📊 Data Analytics Specific Tips</div>', unsafe_allow_html=True)
    # # for tip in tips_da:
    #     st.markdown(f'<div class="tip-card" style="border-color:rgba(52,211,153,0.2);color:#6ee7b7">📊 {tip}</div>', unsafe_allow_html=True)

    if st.session_state.analysis_done:
        mr = st.session_state.match_result
        if mr["missing_skills"]:
            st.markdown('<hr class="divider">', unsafe_allow_html=True)
            st.markdown('<div style="color:#fbbf24;font-weight:700;margin:16px 0 8px 0">⚠️ Personalised Tips for Your Resume</div>', unsafe_allow_html=True)
            missing_str = ", ".join(mr["missing_skills"][:3])
            st.markdown(f'<div class="tip-card" style="border-color:rgba(251,191,36,0.2);color:#fcd34d">🎯 You are missing: <strong>{missing_str}</strong>. Add a short project or "Currently Learning" note for each.</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="tip-card" style="border-color:rgba(251,191,36,0.2);color:#fcd34d">🎯 Your matched skills ({", ".join(mr["matched_skills"][:3])}) need outcome metrics. Add numbers wherever possible.</div>', unsafe_allow_html=True)

# ── Footer ──
st.markdown('<hr class="divider">', unsafe_allow_html=True)
st.markdown("""
<div style="text-align:center;padding:16px 0;color:#374151;font-size:0.78rem">
    AI-Powered Placement Preparation Copilot with Resume Analysis ·
    Python · NLP · TF-IDF · Cosine Similarity · Groq AI
</div>
""", unsafe_allow_html=True)
