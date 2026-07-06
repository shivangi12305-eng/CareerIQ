import streamlit as st
import pandas as pd
import plotly.express as px
from pypdf import PdfReader

# -----------------------------
# PAGE CONFIG
# -----------------------------

st.set_page_config(
    page_title="CareerIQ",
    page_icon="💼",
    layout="wide"
)

# -----------------------------
# HELPER: split comma-separated skills without breaking multi-word skills
# -----------------------------

def split_skills(value):
    """Split a comma-separated skills string into a clean list,
    preserving multi-word skills like 'Power BI' or 'Machine Learning'."""
    if pd.isna(value):
        return []
    return [s.strip() for s in str(value).split(",") if s.strip()]


def apply_link_html(url, label="Apply Now →"):
    """Render an Apply link only if the URL looks valid; otherwise show a
    disabled-looking label instead of a broken '#' or 'Not Specified' link."""
    url = (url or "").strip()
    if url.lower().startswith(("http://", "https://")):
        return f"<a class='ciq-apply-link' href='{url}' target='_blank'>{label}</a>"
    return "<span style='color:#98a2b3; font-weight:600; font-size:0.85rem;'>Link unavailable</span>"


LOGO_COLORS = ["#3B6DF0", "#16A34A", "#F5871F", "#8B5CF6", "#EC4899"]


def days_ago_label(posted_date_value):
    """Turn a posted_date value into a friendly 'X days ago' label."""
    d = pd.to_datetime(posted_date_value, errors="coerce")
    if pd.isna(d):
        return "Recently"
    days = (pd.Timestamp.now() - d).days
    if days <= 0:
        return "Today"
    if days == 1:
        return "1 day ago"
    return f"{days} days ago"


def job_logo_html(row, color):
    initial = str(row["company"]).strip()[0].upper() if str(row["company"]).strip() else "?"
    return (
        f"<div class='ciq-job-logo' "
        f"style='background:{color}; box-shadow: 0 0 0 3px {color}33, 0 6px 16px {color}66;'>"
        f"{initial}</div>"
    )


def job_meta_html(row):
    return f"<div class='ciq-meta'>{row['company']} · {row['location']} · {row['experience']}</div>"


def job_badges_html(row):
    return (
        f"<div class='ciq-badge'>{row['salary']}</div>"
        f"<div class='ciq-badge'>{row['employment_type']}</div>"
    )


def job_skill_pills_html(row, limit=6):
    skills_preview = split_skills(row["skills"])[:limit]
    return "".join(f"<span class='ciq-skill-pill'>{s}</span>" for s in skills_preview)


def page_header(icon, bg, fg, title, subtitle):
    st.markdown(
        f"""
        <div class="ciq-page-header">
            <div class="ciq-page-header-icon" style="background:{bg}; color:{fg};">{icon}</div>
            <div>
                <div class="ciq-page-header-title">{title}</div>
                <div class="ciq-page-header-subtitle">{subtitle}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

# -----------------------------
# LOAD DATA
# -----------------------------

try:
    df = pd.read_csv("jobs.csv")
except FileNotFoundError:
    st.error("Could not find 'jobs.csv'. Please make sure the file exists in the app directory.")
    st.stop()

required_columns = [
    "job_title",
    "company",
    "location",
    "salary",
    "employment_type",
    "experience",
    "posted_date",
    "skills",
    "description",
    "source",
    "apply_link"
]

for col in required_columns:
    if col not in df.columns:
        df[col] = "Not Specified"

    df[col] = df[col].fillna("Not Specified").astype(str)

# -----------------------------
# SESSION
# -----------------------------

if "saved_jobs" not in st.session_state:
    st.session_state.saved_jobs = []

# -----------------------------
# STYLING
# -----------------------------

st.markdown(
    """
    <style>
    div[data-testid="stHorizontalBlock"] {
        align-items: stretch;
    }
    div[data-testid="stHorizontalBlock"] > div[data-testid="column"] > div {
        height: 100%;
    }
    .ciq-topbar {
        display: flex;
        align-items: center;
        gap: 0.6rem;
        margin-bottom: 0.25rem;
    }
    .ciq-topbar .logo {
        font-size: 2rem;
        font-weight: 800;
        color: #101828;
        letter-spacing: -0.02em;
    }
    .ciq-topbar .logo span {
        color: #3B6DF0;
    }
    .ciq-hero-card {
        background: linear-gradient(135deg, #eaf1ff 0%, #f4f7fd 100%);
        border: 1px solid #dbe6fb;
        border-radius: 14px;
        padding: 1.9rem 2.1rem;
        height: 100%;
    }
    .ciq-hero-card h1 {
        font-size: 1.85rem;
        font-weight: 800;
        color: #101828;
        margin: 0 0 0.5rem 0;
        line-height: 1.25;
    }
    .ciq-hero-card p {
        color: #475467;
        font-size: 1rem;
        margin: 0;
    }
    .ciq-avatar {
        width: 64px;
        height: 64px;
        border-radius: 50%;
        background: #e8effe;
        color: #2a5298;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.8rem;
        margin: 0 auto 0.9rem auto;
    }
    .ciq-card {
        background: #ffffff;
        border: 1px solid #e6e9ef;
        border-radius: 12px;
        padding: 1.4rem 1.5rem;
        box-shadow: 0 1px 3px rgba(16, 24, 40, 0.04);
    }
    .ciq-section-title {
        font-weight: 700;
        font-size: 1.05rem;
        color: #101828;
        margin-bottom: 0.9rem;
        letter-spacing: -0.01em;
    }
    .ciq-badge {
        display: inline-block;
        background: #eef4ff;
        color: #2a5298;
        font-size: 0.75rem;
        font-weight: 600;
        padding: 0.15rem 0.6rem;
        border-radius: 999px;
        margin-right: 0.4rem;
    }
    .ciq-stat-card {
        background: #ffffff;
        border: 1px solid #e6e9ef;
        border-radius: 12px;
        padding: 1rem 1.1rem;
        display: flex;
        align-items: center;
        gap: 0.8rem;
        height: 100%;
    }
    .ciq-stat-icon {
        width: 42px;
        height: 42px;
        min-width: 42px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.2rem;
    }
    .ciq-stat-label {
        font-size: 0.8rem;
        color: #667085;
        margin-bottom: 0.1rem;
    }
    .ciq-stat-value {
        font-size: 1.35rem;
        font-weight: 700;
        color: #101828;
        line-height: 1.1;
    }
    .ciq-job-logo {
        width: 54px;
        height: 54px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 1.35rem;
        color: #ffffff;
        border: 2px solid rgba(255, 255, 255, 0.85);
        margin-bottom: 0.7rem;
    }
    .ciq-skill-pill {
        display: inline-block;
        background: #f2f4f7;
        color: #344054;
        font-size: 0.72rem;
        font-weight: 600;
        padding: 0.15rem 0.55rem;
        border-radius: 6px;
        margin: 0 0.3rem 0.3rem 0;
    }
    .ciq-apply-link {
        color: #2a5298;
        font-weight: 600;
        font-size: 0.85rem;
        text-decoration: none;
    }
    .ciq-apply-link:hover {
        text-decoration: underline;
    }
    .ciq-meta {
        color: #667085;
        font-size: 0.82rem;
        margin-bottom: 0.5rem;
    }
    .ciq-quick-card {
        background: #ffffff;
        border: 1px solid #e6e9ef;
        border-radius: 12px;
        padding: 1.1rem 1.2rem;
        height: 100%;
    }
    .ciq-quick-icon {
        width: 40px;
        height: 40px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.1rem;
        margin-bottom: 0.6rem;
    }
    .ciq-page-header {
        display: flex;
        align-items: center;
        gap: 0.9rem;
        margin-bottom: 1.2rem;
    }
    .ciq-page-header-icon {
        width: 46px;
        height: 46px;
        min-width: 46px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.3rem;
    }
    .ciq-page-header-title {
        font-size: 1.35rem;
        font-weight: 800;
        color: #101828;
        line-height: 1.2;
    }
    .ciq-page-header-subtitle {
        color: #667085;
        font-size: 0.9rem;
    }
    .ciq-chart-title {
        font-weight: 700;
        font-size: 0.95rem;
        color: #101828;
        margin-bottom: 0.4rem;
    }
    .ciq-feature-item {
        display: flex;
        align-items: flex-start;
        gap: 0.7rem;
        margin-bottom: 0.9rem;
    }
    .ciq-feature-icon {
        width: 34px;
        height: 34px;
        min-width: 34px;
        border-radius: 9px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.95rem;
        background: #e8effe;
        color: #2a5298;
    }
    .ciq-tech-pill {
        display: inline-block;
        background: #101828;
        color: #ffffff;
        font-size: 0.78rem;
        font-weight: 600;
        padding: 0.3rem 0.8rem;
        border-radius: 999px;
        margin: 0 0.4rem 0.4rem 0;
    }
    </style>

    <div class="ciq-topbar">
        <span class="logo">💼 Career<span>IQ</span></span>
    </div>
    """,
    unsafe_allow_html=True
)

st.caption("Smart career assistant — discover jobs, benchmark your resume, and track hiring trends.")
st.divider()

# -----------------------------
# NAVIGATION (session-state based so cards/buttons can redirect)
# -----------------------------

PAGES = ["Home", "Find Jobs", "Resume Check", "Saved Jobs", "Job Trends", "About"]

if "active_page" not in st.session_state:
    st.session_state.active_page = "Home"


def go_to(page_name):
    st.session_state.active_page = page_name


nav_cols = st.columns(len(PAGES))

for nav_col, page_name in zip(nav_cols, PAGES):
    with nav_col:
        is_active = st.session_state.active_page == page_name
        st.button(
            page_name,
            key=f"nav_{page_name}",
            use_container_width=True,
            type="primary" if is_active else "secondary",
            on_click=go_to,
            args=(page_name,)
        )

st.write("")

# =====================================================
# HOME
# =====================================================

if st.session_state.active_page == "Home":

    # ---- derive new-this-week count ----

    posted_parsed = pd.to_datetime(df["posted_date"], errors="coerce")
    now_ts = pd.Timestamp.now()
    days_ago_series = (now_ts - posted_parsed).dt.days
    new_this_week = int((days_ago_series <= 7).sum()) if days_ago_series.notna().any() else 0

    # ---- top: login card + hero card ----

    left, right = st.columns([1, 2], gap="large")

    with left:

        with st.container(border=True):

            st.markdown(
                "<div class='ciq-avatar'>🧑</div>"
                "<div style='text-align:center; font-weight:700; font-size:1.15rem;'>Welcome Back!</div>"
                "<div style='text-align:center; color:#667085; font-size:0.85rem; margin-bottom:0.9rem;'>"
                "Log in to your CareerIQ account</div>",
                unsafe_allow_html=True
            )

            email = st.text_input(
                "Email",
                placeholder="Email address",
                label_visibility="collapsed"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Password",
                label_visibility="collapsed"
            )

            r1, r2 = st.columns([1, 1])

            with r1:
                st.checkbox("Remember me")

            with r2:
                st.markdown(
                    "<div style='text-align:right; padding-top:0.4rem;'>"
                    "<a class='ciq-apply-link' href='#'>Forgot password?</a></div>",
                    unsafe_allow_html=True
                )

            st.button("Login", use_container_width=True, type="primary")

            st.markdown(
                "<div style='text-align:center; color:#98a2b3; font-size:0.8rem; margin:0.6rem 0;'>or</div>",
                unsafe_allow_html=True
            )

            st.button("Continue as Guest", use_container_width=True)

            st.markdown(
                "<div style='text-align:center; font-size:0.85rem; margin-top:0.6rem;'>"
                "Don't have an account? <a class='ciq-apply-link' href='#'>Sign up</a></div>",
                unsafe_allow_html=True
            )

    with right:

        st.markdown(
            """
            <div class="ciq-hero-card">
                <h1>Find the right job.<br>Build the right future.</h1>
                <p>Search jobs, check your resume, and discover skills to grow.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")

    # ---- stat cards ----

    stats = [
        ("💼", "#e8effe", "#2a5298", "Jobs Available", f"{len(df):,}", "Total Jobs"),
        ("🏢", "#e6f6ee", "#12704a", "Companies", f"{df['company'].nunique():,}", "Total Companies"),
        ("📍", "#fdf1e3", "#b5460b", "Locations", f"{df['location'].nunique():,}", "Cities Covered"),
        ("📈", "#f2ecfd", "#6941c6", "New Jobs", f"{new_this_week:,}", "This Week"),
    ]

    stat_cols = st.columns(4)

    for col, (icon, bg, fg, label, value, sub) in zip(stat_cols, stats):
        with col:
            st.markdown(
                f"""
                <div class="ciq-stat-card">
                    <div class="ciq-stat-icon" style="background:{bg}; color:{fg};">{icon}</div>
                    <div>
                        <div class="ciq-stat-label">{label}</div>
                        <div class="ciq-stat-value">{value}</div>
                        <div class="ciq-stat-label">{sub}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.write("")

    # ---- recently added jobs ----

    header_col, link_col = st.columns([3, 1])

    with header_col:
        st.markdown(
            "<div class='ciq-section-title'>Recently Added Jobs</div>",
            unsafe_allow_html=True
        )

    with link_col:
        st.button(
            "See all →",
            key="see_all_jobs",
            on_click=go_to,
            args=("Find Jobs",)
        )

    job_cols = st.columns(3)

    for i, (col, (_, row)) in enumerate(zip(job_cols, df.head(3).iterrows())):

        with col:
            with st.container(border=True):

                color = LOGO_COLORS[i % len(LOGO_COLORS)]

                st.markdown(job_logo_html(row, color), unsafe_allow_html=True)

                st.markdown(f"**{row['job_title']}**")
                st.markdown(job_meta_html(row), unsafe_allow_html=True)
                st.markdown(job_badges_html(row), unsafe_allow_html=True)

                pills_html = job_skill_pills_html(row, limit=4)
                if pills_html:
                    st.markdown(pills_html, unsafe_allow_html=True)

                st.markdown(
                    f"<div style='margin-top:0.6rem; font-size:0.8rem; color:#98a2b3;'>"
                    f"{days_ago_label(row['posted_date'])} &nbsp;·&nbsp; "
                    f"{apply_link_html(row['apply_link'])}</div>",
                    unsafe_allow_html=True
                )

    st.write("")

    # ---- quick access row ----

    quick_links = [
        ("🔍", "#e8effe", "#2a5298", "Find Jobs", "Search and filter jobs that match you"),
        ("📄", "#e6f6ee", "#12704a", "Resume Check", "Upload your resume and get feedback"),
        ("🔖", "#f2ecfd", "#6941c6", "Saved Jobs", "Save jobs and apply later with ease"),
        ("📊", "#fdf1e3", "#b5460b", "Job Trends", "Explore market trends and in-demand skills"),
    ]

    quick_cols = st.columns(4)

    for col, (icon, bg, fg, title, desc) in zip(quick_cols, quick_links):
        with col:
            with st.container(border=True):
                st.markdown(
                    f"<div class='ciq-quick-icon' style='background:{bg}; color:{fg};'>{icon}</div>"
                    f"<div style='font-weight:700; margin-bottom:0.2rem;'>{title}</div>"
                    f"<div style='color:#667085; font-size:0.82rem; margin-bottom:0.7rem;'>{desc}</div>",
                    unsafe_allow_html=True
                )
                st.button(
                    "Open →",
                    key=f"quick_{title}",
                    use_container_width=True,
                    on_click=go_to,
                    args=(title,)
                )

# =====================================================
# FIND JOBS
# =====================================================

elif st.session_state.active_page == "Find Jobs":

    page_header(
        "🔍", "#e8effe", "#2a5298",
        "Find Jobs",
        "Search and filter thousands of listings to find your next role."
    )

    with st.container(border=True):

        col1, col2, col3 = st.columns(3)

        with col1:
            role = st.selectbox(
                "Job Role",
                ["All"] + sorted(df["job_title"].unique())
            )

            company = st.selectbox(
                "Company",
                ["All"] + sorted(df["company"].unique())
            )

        with col2:
            location = st.selectbox(
                "Location",
                ["All"] + sorted(df["location"].unique())
            )

            experience = st.selectbox(
                "Experience",
                ["All"] + sorted(df["experience"].unique())
            )

        with col3:
            employment = st.selectbox(
                "Employment Type",
                ["All"] + sorted(df["employment_type"].unique())
            )

            skill = st.text_input(
                "Skill",
                placeholder="Python, SQL..."
            )

    filtered_df = df.copy()

    if role != "All":
        filtered_df = filtered_df[
            filtered_df["job_title"] == role
        ]

    if company != "All":
        filtered_df = filtered_df[
            filtered_df["company"] == company
        ]

    if location != "All":
        filtered_df = filtered_df[
            filtered_df["location"] == location
        ]

    if experience != "All":
        filtered_df = filtered_df[
            filtered_df["experience"] == experience
        ]

    if employment != "All":
        filtered_df = filtered_df[
            filtered_df["employment_type"] == employment
        ]

    if skill:
        filtered_df = filtered_df[
            filtered_df["skills"].str.contains(
                skill,
                case=False,
                na=False
            )
        ]

    st.write("")

    if filtered_df.empty:
        st.warning("No jobs found. Try adjusting your filters.")
    else:

        st.markdown(
            f"<div class='ciq-section-title'>{len(filtered_df)} Jobs Found</div>",
            unsafe_allow_html=True
        )

        for pos, (index, row) in enumerate(filtered_df.iterrows()):

            with st.container(border=True):

                logo_col, info_col, action_col = st.columns([0.6, 3.4, 1])

                color = LOGO_COLORS[pos % len(LOGO_COLORS)]

                with logo_col:
                    st.markdown(job_logo_html(row, color), unsafe_allow_html=True)

                with info_col:
                    st.markdown(f"**{row['job_title']}**")
                    st.markdown(job_meta_html(row), unsafe_allow_html=True)
                    st.markdown(job_badges_html(row), unsafe_allow_html=True)

                    pills_html = job_skill_pills_html(row)
                    if pills_html:
                        st.markdown(pills_html, unsafe_allow_html=True)

                    st.markdown(
                        f"<div style='margin-top:0.4rem; font-size:0.8rem; color:#98a2b3;'>"
                        f"{days_ago_label(row['posted_date'])}</div>",
                        unsafe_allow_html=True
                    )

                with action_col:

                    if str(row["apply_link"]).strip().lower().startswith(("http://", "https://")):
                        st.link_button(
                            "Apply",
                            row["apply_link"],
                            use_container_width=True
                        )
                    else:
                        st.button(
                            "Link unavailable",
                            key=f"nolink_{index}",
                            disabled=True,
                            use_container_width=True
                        )

                    if st.button(
                        "Save Job",
                        key=f"save_{index}",
                        use_container_width=True
                    ):

                        job = row.to_dict()

                        if job not in st.session_state.saved_jobs:

                            st.session_state.saved_jobs.append(job)

                            st.success("Job Saved")

                        else:

                            st.info("Already Saved")

                with st.expander("View Description"):

                    st.write(row["description"])

                    st.caption(f"Source: {row['source']}")

# =====================================================
# RESUME CHECK
# =====================================================

elif st.session_state.active_page == "Resume Check":

    page_header(
        "📄", "#e6f6ee", "#12704a",
        "Resume Analyzer",
        "Upload your resume and compare it with a target job role."
    )

    with st.container(border=True):

        upload_col, role_col = st.columns([2, 1])

        with upload_col:
            resume = st.file_uploader(
                "Upload Resume (PDF)",
                type=["pdf"]
            )

        with role_col:
            target_role = st.selectbox(
                "Target Role",
                sorted(df["job_title"].unique())
            )

    skill_list = [
        "Python",
        "SQL",
        "Excel",
        "Power BI",
        "Tableau",
        "Java",
        "DSA",
        "React",
        "Machine Learning",
        "Pandas",
        "NumPy",
        "MySQL",
        "MongoDB",
        "HTML",
        "CSS",
        "JavaScript",
        "NodeJS",
        "TensorFlow",
        "Git",
        "Docker",
        "AWS"
    ]

    if resume is not None:

        reader = PdfReader(resume)

        resume_text = ""

        for page in reader.pages:

            text = page.extract_text()

            if text:
                resume_text += text

        # ----------------------------
        # Skills Found (from the curated skill_list)
        # ----------------------------

        resume_text_compact = resume_text.lower().replace(" ", "")

        found_skills = []

        for sk in skill_list:

            if sk.lower().replace(" ", "") in resume_text_compact:
                found_skills.append(sk)

        # ----------------------------
        # Required Skills (from jobs.csv for the target role)
        # FIX: split only on commas so multi-word skills like
        # "Power BI" or "Machine Learning" are not broken apart.
        # ----------------------------

        role_df = df[df["job_title"] == target_role]

        required_skills_raw = []

        for skills in role_df["skills"]:
            required_skills_raw.extend(split_skills(skills))

        # Deduplicate case-insensitively, keeping original casing from the CSV
        required_skills_map = {}
        for sk in required_skills_raw:
            required_skills_map.setdefault(sk.lower(), sk)

        required_skills = sorted(required_skills_map.values())

        # ----------------------------
        # Match found_skills against required_skills case-insensitively
        # ----------------------------

        found_lower = {sk.lower() for sk in found_skills}

        matched_skills = [
            orig for low, orig in required_skills_map.items()
            if low in found_lower
        ]

        missing_skills = [
            orig for low, orig in required_skills_map.items()
            if low not in found_lower
        ]

        if len(required_skills) > 0:

            score = round(
                len(matched_skills) /
                len(required_skills) * 100,
                2
            )

        else:

            score = 0

        # ----------------------------
        # Dashboard
        # ----------------------------

        st.write("")

        resume_stats = [
            ("🎯", "#e8effe", "#2a5298", "Resume Score", f"{score}%"),
            ("✅", "#e6f6ee", "#12704a", "Matched Skills", str(len(matched_skills))),
            ("⚠️", "#fdf1e3", "#b5460b", "Missing Skills", str(len(missing_skills))),
        ]

        stat_cols = st.columns(3)

        for col, (icon, bg, fg, label, value) in zip(stat_cols, resume_stats):
            with col:
                st.markdown(
                    f"""
                    <div class="ciq-stat-card">
                        <div class="ciq-stat-icon" style="background:{bg}; color:{fg};">{icon}</div>
                        <div>
                            <div class="ciq-stat-label">{label}</div>
                            <div class="ciq-stat-value">{value}</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        st.write("")
        st.progress(score / 100)

        # ----------------------------
        # Feedback
        # ----------------------------

        if score >= 80:

            st.success(
                "Excellent! Your resume matches this role very well."
            )

        elif score >= 60:

            st.warning(
                "Good start. Add a few more skills to improve."
            )

        else:

            st.error(
                "Your resume needs improvement for this role."
            )

        # ----------------------------
        # Skills
        # ----------------------------

        st.write("")

        left, right = st.columns(2)

        with left:

            with st.container(border=True):
                st.markdown(
                    "<div class='ciq-section-title'>Skills Found</div>",
                    unsafe_allow_html=True
                )

                if found_skills:
                    pills = "".join(
                        f"<span class='ciq-skill-pill' style='background:#e6f6ee; color:#12704a;'>{sk}</span>"
                        for sk in found_skills
                    )
                    st.markdown(pills, unsafe_allow_html=True)
                else:
                    st.info("No matching skills found.")

        with right:

            with st.container(border=True):
                st.markdown(
                    "<div class='ciq-section-title'>Missing Skills</div>",
                    unsafe_allow_html=True
                )

                if missing_skills:

                    pills = "".join(
                        f"<span class='ciq-skill-pill' style='background:#fdf1e3; color:#b5460b;'>{sk}</span>"
                        for sk in missing_skills
                    )
                    st.markdown(pills, unsafe_allow_html=True)

                else:

                    st.success("No missing skills.")

        # ----------------------------
        # Suggestions
        # ----------------------------

        st.write("")

        with st.container(border=True):

            st.markdown(
                "<div class='ciq-section-title'>Suggestions</div>",
                unsafe_allow_html=True
            )

            suggestions = []

            if "project" not in resume_text.lower():
                suggestions.append(
                    "Add a Projects section."
                )

            if "github" not in resume_text.lower():
                suggestions.append(
                    "Add your GitHub profile."
                )

            if "linkedin" not in resume_text.lower():
                suggestions.append(
                    "Add your LinkedIn profile."
                )

            if len(found_skills) < 5:
                suggestions.append(
                    "Include more technical skills."
                )

            if len(missing_skills):
                suggestions.append(
                    "Build projects using the missing skills."
                )

            if len(suggestions) == 0:

                suggestions.append(
                    "Your resume looks good."
                )

            for point in suggestions:
                st.write(f"• {point}")

        # ----------------------------
        # Learning Plan
        # ----------------------------

        st.write("")

        with st.container(border=True):

            st.markdown(
                "<div class='ciq-section-title'>Learning Plan</div>",
                unsafe_allow_html=True
            )

            if missing_skills:

                for i, sk in enumerate(missing_skills, start=1):

                    st.write(f"{i}. Learn **{sk}**")

            else:

                st.success(
                    "You already match this role."
                )

        # ----------------------------
        # Download Report
        # ----------------------------

        report = f"""
CareerIQ Resume Report

Target Role:
{target_role}

Resume Score:
{score}%

Matched Skills:
{", ".join(matched_skills)}

Missing Skills:
{", ".join(missing_skills)}

Suggestions:
{chr(10).join(suggestions)}
"""

        st.write("")

        st.download_button(
            "⬇ Download Report",
            report,
            "CareerIQ_Report.txt",
            "text/plain",
            use_container_width=True,
            type="primary"
        )

# =====================================================
# SAVED JOBS
# =====================================================

elif st.session_state.active_page == "Saved Jobs":

    page_header(
        "🔖", "#f2ecfd", "#6941c6",
        "Saved Jobs",
        "Jobs you've bookmarked to apply for later."
    )

    if len(st.session_state.saved_jobs) == 0:

        st.info("You haven't saved any jobs yet. Save jobs from the Find Jobs page.")

        if st.button("Go to Find Jobs →", on_click=go_to, args=("Find Jobs",)):
            pass

    else:

        st.markdown(
            f"<div class='ciq-section-title'>{len(st.session_state.saved_jobs)} Saved Jobs</div>",
            unsafe_allow_html=True
        )

        for i, job in enumerate(st.session_state.saved_jobs):

            with st.container(border=True):

                logo_col, info_col, action_col = st.columns([0.6, 3.4, 1])

                color = LOGO_COLORS[i % len(LOGO_COLORS)]

                with logo_col:
                    st.markdown(job_logo_html(job, color), unsafe_allow_html=True)

                with info_col:
                    st.markdown(f"**{job['job_title']}**")
                    st.markdown(job_meta_html(job), unsafe_allow_html=True)
                    st.markdown(job_badges_html(job), unsafe_allow_html=True)

                    pills_html = job_skill_pills_html(job)
                    if pills_html:
                        st.markdown(pills_html, unsafe_allow_html=True)

                with action_col:

                    if str(job["apply_link"]).strip().lower().startswith(("http://", "https://")):
                        st.link_button(
                            "Apply",
                            job["apply_link"],
                            use_container_width=True
                        )
                    else:
                        st.button(
                            "Link unavailable",
                            key=f"nolink_saved_{i}",
                            disabled=True,
                            use_container_width=True
                        )

                    if st.button(
                        "Remove",
                        key=f"remove_{i}",
                        use_container_width=True
                    ):

                        st.session_state.saved_jobs.pop(i)
                        st.rerun()

# =====================================================
# JOB TRENDS
# =====================================================

elif st.session_state.active_page == "Job Trends":

    page_header(
        "📊", "#fdf1e3", "#b5460b",
        "Job Market Insights",
        "Explore in-demand skills, top hiring companies, and popular roles."
    )

    # FIX: split on commas only (not spaces) so multi-word skills
    # like "Power BI" and "Machine Learning" are counted correctly.
    all_skills = []

    for skills in df["skills"]:
        all_skills.extend(split_skills(skills))

    if all_skills:
        skill_df = (
            pd.Series(all_skills)
            .value_counts()
            .head(10)
            .reset_index()
        )
        skill_df.columns = ["Skill", "Count"]
    else:
        skill_df = pd.DataFrame(columns=["Skill", "Count"])

    company_df = (
        df["company"]
        .value_counts()
        .head(10)
        .reset_index()
    )

    company_df.columns = [
        "Company",
        "Jobs"
    ]

    role_df = (
        df["job_title"]
        .value_counts()
        .head(10)
        .reset_index()
    )

    role_df.columns = [
        "Role",
        "Jobs"
    ]

    location_df = (
        df["location"]
        .value_counts()
        .head(10)
        .reset_index()
    )

    location_df.columns = [
        "Location",
        "Jobs"
    ]

    BRAND_COLOR = "#2a5298"

    def styled_chart(fig):
        fig.update_traces(marker_color=BRAND_COLOR)
        fig.update_layout(
            margin=dict(l=10, r=10, t=10, b=10),
            height=320,
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
        )
        return fig

    col1, col2 = st.columns(2)

    with col1:

        with st.container(border=True):
            st.markdown("<div class='ciq-chart-title'>🔥 Top Skills</div>", unsafe_allow_html=True)

            fig = px.bar(skill_df, x="Skill", y="Count")
            st.plotly_chart(styled_chart(fig), use_container_width=True)

    with col2:

        with st.container(border=True):
            st.markdown("<div class='ciq-chart-title'>🏢 Top Companies</div>", unsafe_allow_html=True)

            fig = px.bar(company_df, x="Company", y="Jobs")
            st.plotly_chart(styled_chart(fig), use_container_width=True)

    col3, col4 = st.columns(2)

    with col3:

        with st.container(border=True):
            st.markdown("<div class='ciq-chart-title'>💼 Popular Roles</div>", unsafe_allow_html=True)

            fig = px.bar(role_df, x="Role", y="Jobs")
            st.plotly_chart(styled_chart(fig), use_container_width=True)

    with col4:

        with st.container(border=True):
            st.markdown("<div class='ciq-chart-title'>📍 Top Locations</div>", unsafe_allow_html=True)

            fig = px.bar(location_df, x="Location", y="Jobs")
            st.plotly_chart(styled_chart(fig), use_container_width=True)

# =====================================================
# ABOUT
# =====================================================

elif st.session_state.active_page == "About":

    page_header(
        "ℹ️", "#e8effe", "#2a5298",
        "About CareerIQ",
        "A career guidance platform built for students and freshers."
    )

    left, right = st.columns(2, gap="large")

    with left:
        with st.container(border=True):

            st.markdown(
                "<div class='ciq-section-title'>What you can do</div>",
                unsafe_allow_html=True
            )

            features = [
                ("🔍", "Search Jobs", "Filter thousands of listings by role, location, and skills."),
                ("📄", "Resume Analysis", "Benchmark your resume against real job requirements."),
                ("🔖", "Save Jobs", "Bookmark roles and apply whenever you're ready."),
                ("📊", "Market Insights", "See which skills, companies, and roles are trending."),
                ("🎯", "Skill Recommendations", "Get a personalized learning plan to close skill gaps."),
            ]

            for icon, title, desc in features:
                st.markdown(
                    f"""
                    <div class="ciq-feature-item">
                        <div class="ciq-feature-icon">{icon}</div>
                        <div>
                            <div style="font-weight:700;">{title}</div>
                            <div style="color:#667085; font-size:0.85rem;">{desc}</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    with right:
        with st.container(border=True):

            st.markdown(
                "<div class='ciq-section-title'>Built With</div>",
                unsafe_allow_html=True
            )

            tech_stack = ["Python", "Streamlit", "Pandas", "Plotly", "PyPDF"]

            pills = "".join(f"<span class='ciq-tech-pill'>{t}</span>" for t in tech_stack)

            st.markdown(pills, unsafe_allow_html=True)

            st.write("")
            st.markdown(
                "<div class='ciq-section-title'>Our Mission</div>",
                unsafe_allow_html=True
            )

            st.write(
                "CareerIQ exists to make the job search less overwhelming — one place to "
                "discover relevant openings, understand where your resume stands, and see "
                "what skills the market actually wants."
            )

