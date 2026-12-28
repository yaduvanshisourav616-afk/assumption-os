
import sqlite3
from contextlib import contextmanager

import streamlit as st

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="AssumptionOS | Founder Workspace",
    page_icon="💡",
    layout="wide",
    initial_sidebar_state="expanded",
)

DB_NAME = "assumptionos.db"

RISKS = ["Low", "Medium", "High"]
STATUSES = ["Untested", "Needs Evidence", "Testing", "Validated"]
OUTCOMES = ["Supports", "Contradicts", "Inconclusive"]


# --------------------------------------------------
# 2. PROFESSIONAL DESIGN
# --------------------------------------------------
st.markdown("""

<style>
    /* Main application */
    .stApp {
        background-color: #F7F8FC;
        color: #172033;
    }

    /* Main text */
    .stApp p,
    .stApp label,
    .stApp li,
    .stApp span,
    .stApp div[data-testid="stMarkdownContainer"] {
        color: #172033;
    }

    /* Main headings */
    .stApp h1,
    .stApp h2,
    .stApp h3,
    .stApp h4 {
        color: #111827;
        font-weight: 700;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #111827;
    }

    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] {
        color: #F9FAFB;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #FFFFFF;
    }

    /* Inputs and dropdowns */
    .stApp input,
    .stApp textarea,
    .stApp [data-baseweb="select"] > div {
        color: #111827 !important;
        background-color: #FFFFFF !important;
        border-color: #CBD5E1 !important;
    }

    .stApp input::placeholder,
    .stApp textarea::placeholder {
        color: #64748B !important;
        opacity: 1;
    }

    /* Buttons */
    .stApp button {
        font-weight: 600;
    }

    .stApp button[kind="primary"] {
        background-color: #5B3DF5;
        color: #FFFFFF !important;
        border: 1px solid #5B3DF5;
    }

    .stApp button[kind="secondary"] {
        background-color: #FFFFFF;
        color: #172033 !important;
        border: 1px solid #CBD5E1;
    }

    /* Dashboard metric cards */
    .metric-card {
        background-color: #FFFFFF;
        border: 1px solid #DCE2EC;
        border-radius: 14px;
        padding: 20px;
        min-height: 120px;
    }

    .metric-label {
        color: #475569 !important;
        font-size: 14px;
        font-weight: 600;
    }

    .metric-value {
        color: #111827 !important;
        font-size: 30px;
        font-weight: 800;
    }

    /* Hero section */
    .hero {
        background: linear-gradient(120deg, #172554, #4C1D95);
        padding: 30px;
        border-radius: 18px;
        margin: 10px 0 24px 0;
    }

    .hero h1 {
        color: #FFFFFF !important;
        font-size: 34px;
    }

    .hero p {
        color: #F3F4F6 !important;
        font-size: 16px;
        line-height: 1.7;
    }

    /* Captions and helper text */
    .stApp [data-testid="stCaptionContainer"] {
        color: #475569 !important;
    }

    /* Containers and forms */
    [data-testid="stVerticalBlockBorderWrapper"],
    div[data-testid="stForm"] {
        border-color: #DCE2EC;
        border-radius: 12px;
    }

    /* Links */
    .stApp a {
        color: #4F46E5;
        text-decoration: underline;
    }

    /* Dividers */
    .stApp hr {
        border-color: #DCE2EC;
    }
</style>

""", unsafe_allow_html=True)


# --------------------------------------------------
# 3. DATABASE
# --------------------------------------------------
@contextmanager
def db_connection():
    conn = sqlite3.connect(DB_NAME, timeout=10)
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def initialize_database():
    with db_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS ideas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                idea_name TEXT NOT NULL,
                problem TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS assumptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                idea_id INTEGER NOT NULL,
                assumption_text TEXT NOT NULL,
                risk_level TEXT NOT NULL DEFAULT 'Medium',
                status TEXT NOT NULL DEFAULT 'Untested',
                FOREIGN KEY (idea_id) REFERENCES ideas(id)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS evidence (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                assumption_id INTEGER NOT NULL,
                finding TEXT NOT NULL,
                source TEXT NOT NULL,
                outcome TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (assumption_id)
                    REFERENCES assumptions(id)
            )
        """)


def fetch_all(query, params=()):
    with db_connection() as conn:
        return conn.execute(query, params).fetchall()


def run_query(query, params=()):
    with db_connection() as conn:
        conn.execute(query, params)


initialize_database()


# --------------------------------------------------
# 4. LOAD REAL DATABASE DATA
# --------------------------------------------------
ideas = fetch_all("""
    SELECT id, idea_name, problem
    FROM ideas
    ORDER BY id DESC
""")

assumptions = fetch_all("""
    SELECT a.id, a.idea_id, a.assumption_text,
           a.risk_level, a.status, i.idea_name
    FROM assumptions a
    JOIN ideas i ON i.id = a.idea_id
    ORDER BY a.id DESC
""")

evidence_records = fetch_all("""
    SELECT e.id, e.assumption_id, e.finding, e.source,
           e.outcome, e.created_at, a.assumption_text,
           i.idea_name
    FROM evidence e
    JOIN assumptions a ON a.id = e.assumption_id
    JOIN ideas i ON i.id = a.idea_id
    ORDER BY e.id DESC
""")

high_risk_count = sum(
    1 for a in assumptions if a[3] == "High"
)

untested_count = sum(
    1 for a in assumptions if a[4] == "Untested"
)


# --------------------------------------------------
# 5. SIDEBAR NAVIGATION
# --------------------------------------------------
with st.sidebar:
    st.markdown(
        '<div class="brand">Assumption<span>OS</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="muted">YOUR IDEA VALIDATION WORKSPACE</div>',
        unsafe_allow_html=True,
    )

    st.divider()

    page = st.radio(
        "WORKSPACE",
        ["Overview", "Ideas", "Assumptions", "Evidence"],
        label_visibility="visible",
    )

    st.divider()

    st.markdown("**Your workspace**")
    st.caption(f"{len(ideas)} saved ideas")
    st.caption(f"{len(assumptions)} assumptions")
    st.caption(f"{len(evidence_records)} evidence records")

    st.divider()
    st.markdown(
        '<div class="muted">Turn uncertainty into evidence.</div>',
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# 6. SHARED HEADER
# --------------------------------------------------
st.markdown(
    '<div class="small-note">FOUNDER WORKSPACE / '
    + page.upper()
    + '</div>',
    unsafe_allow_html=True,
)

st.title(page)


# --------------------------------------------------
# 7. OVERVIEW DASHBOARD
# --------------------------------------------------
if page == "Overview":

    st.markdown("""
    <div class="hero">
        <h1>Build with evidence, not guesses.</h1>
        <p>
            Organize your startup ideas, identify risky assumptions,
            and record the evidence that helps you make better decisions.
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    metrics = [
        (col1, "TOTAL IDEAS", len(ideas)),
        (col2, "ASSUMPTIONS", len(assumptions)),
        (col3, "HIGH-RISK", high_risk_count),
        (col4, "EVIDENCE RECORDS", len(evidence_records)),
    ]

    for column, label, value in metrics:
        with column:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")
    left, right = st.columns([1.25, 1])

    with left:
        st.markdown(
            '<div class="section-title">Recent ideas</div>',
            unsafe_allow_html=True,
        )

        if ideas:
            for idea_id, name, problem in ideas[:5]:
                with st.container(border=True):
                    st.markdown(f"**{name}**")
                    st.write(problem)
                    count = sum(
                        1 for a in assumptions if a[1] == idea_id
                    )
                    st.caption(f"{count} linked assumptions")
        else:
            st.info(
                "Your workspace is empty. Create your first idea "
                "from the Ideas page."
            )

    with right:
        st.markdown(
            '<div class="section-title">Needs attention</div>',
            unsafe_allow_html=True,
        )

        attention = [
            a for a in assumptions
            if a[3] == "High" or a[4] in ["Untested", "Needs Evidence"]
        ]

        if attention:
            for a in attention[:6]:
                st.markdown(f"**{a[5]}**")
                st.write(a[2])
                st.caption(f"Risk: {a[3]} · Status: {a[4]}")
                st.divider()
        else:
            st.success(
                "No assumptions currently match these attention filters."
            )

    st.markdown(
        '<div class="section-title">Your validation workflow</div>',
        unsafe_allow_html=True,
    )

    workflow = st.columns(3)
    workflow[0].markdown(
        "**01 · Define**\n\nCreate an idea and identify what must be true."
    )
    workflow[1].markdown(
        "**02 · Investigate**\n\nRecord assumptions, risks, and evidence."
    )
    workflow[2].markdown(
        "**03 · Decide**\n\nReview what you know and what needs testing."
    )


# --------------------------------------------------
# 8. IDEAS PAGE
# --------------------------------------------------
elif page == "Ideas":

    st.write(
        "Capture a problem worth solving and the idea you want to validate."
    )

    with st.expander("＋ Create a new idea", expanded=not bool(ideas)):
        with st.form("new_idea_form"):
            idea_name = st.text_input(
                "Idea name",
                placeholder="e.g. Smart Energy Monitor",
            )
            problem = st.text_area(
                "Problem to solve",
                placeholder="Who experiences this problem, and why?",
            )
            save_idea = st.form_submit_button(
                "Create idea",
                type="primary",
            )

        if save_idea:
            if idea_name.strip() and problem.strip():
                run_query(
                    "INSERT INTO ideas (idea_name, problem) VALUES (?, ?)",
                    (idea_name.strip(), problem.strip()),
                )
                st.success("Your idea has been created.")
                st.rerun()
            else:
                st.warning("Enter both an idea name and a problem.")

    st.markdown(
        '<div class="section-title">All ideas</div>',
        unsafe_allow_html=True,
    )

    if not ideas:
        st.info("No ideas yet. Create your first one above.")

    for idea_id, name, problem in ideas:
        with st.container(border=True):
            st.subheader(name)
            st.write(problem)

            linked = [a for a in assumptions if a[1] == idea_id]
            linked_evidence = sum(
                1 for e in evidence_records
                if any(a[0] == e[1] and a[1] == idea_id for a in assumptions)
            )

            c1, c2, c3 = st.columns(3)
            c1.metric("Assumptions", len(linked))
            c2.metric("High-risk assumptions",
                      sum(1 for a in linked if a[3] == "High"))
            c3.metric("Evidence records", linked_evidence)


# --------------------------------------------------
# 9. ASSUMPTIONS PAGE
# --------------------------------------------------
elif page == "Assumptions":

    st.write(
        "An assumption is something that must be true for an idea to succeed."
    )

    if not ideas:
        st.info("Create an idea before adding assumptions.")
    else:
        idea_map = {i[0]: i[1] for i in ideas}

        with st.expander("＋ Add an assumption", expanded=not bool(assumptions)):
            with st.form("new_assumption_form"):
                selected_idea = st.selectbox(
                    "Related idea",
                    options=list(idea_map.keys()),
                    format_func=lambda key: idea_map[key],
                )
                assumption_text = st.text_area(
                    "What must be true?",
                    placeholder="Customers will pay for this solution.",
                )
                risk = st.selectbox(
                    "Risk level",
                    RISKS,
                    index=1,
                )
                add_assumption = st.form_submit_button(
                    "Add assumption",
                    type="primary",
                )

            if add_assumption:
                if assumption_text.strip():
                    run_query("""
                        INSERT INTO assumptions
                        (idea_id, assumption_text, risk_level, status)
                        VALUES (?, ?, ?, 'Untested')
                    """, (
                        selected_idea,
                        assumption_text.strip(),
                        risk,
                    ))
                    st.success("Assumption added.")
                    st.rerun()
                else:
                    st.warning("Write an assumption first.")

    st.markdown(
        '<div class="section-title">Assumption register</div>',
        unsafe_allow_html=True,
    )

    if assumptions:
        risk_filter = st.multiselect(
            "Filter by risk",
            RISKS,
            default=RISKS,
        )

        status_filter = st.multiselect(
            "Filter by status",
            STATUSES,
            default=STATUSES,
        )

        filtered = [
            a for a in assumptions
            if a[3] in risk_filter and a[4] in status_filter
        ]

        for a_id, idea_id, text, risk, status, idea_name in filtered:
            with st.expander(f"{idea_name} — {text}"):
                st.write(f"**Risk:** {risk}")
                st.write(f"**Status:** {status}")

                with st.form(f"edit_assumption_{a_id}"):
                    new_risk = st.selectbox(
                        "Risk level",
                        RISKS,
                        index=RISKS.index(risk),
                        key=f"risk_{a_id}",
                    )
                    new_status = st.selectbox(
                        "Testing status",
                        STATUSES,
                        index=STATUSES.index(status),
                        key=f"status_{a_id}",
                    )
                    update = st.form_submit_button("Save changes")

                if update:
                    run_query("""
                        UPDATE assumptions
                        SET risk_level = ?, status = ?
                        WHERE id = ?
                    """, (new_risk, new_status, a_id))
                    st.success("Assumption updated.")
                    st.rerun()

                related = [e for e in evidence_records if e[1] == a_id]
                st.caption(f"{len(related)} linked evidence records")
    else:
        st.info("Your assumptions will appear here.")


# --------------------------------------------------
# 10. EVIDENCE PAGE
# --------------------------------------------------
elif page == "Evidence":

    st.write(
        "Record what you discovered, where the information came from, "
        "and what it suggests about an assumption."
    )

    if not assumptions:
        st.info("Add an assumption before recording evidence.")
    else:
        assumption_map = {
            a[0]: f"{a[5]} — {a[2]}"
            for a in assumptions
        }

        with st.expander("＋ Record evidence", expanded=not bool(evidence_records)):
            with st.form("new_evidence_form"):
                selected_assumption = st.selectbox(
                    "Related assumption",
                    options=list(assumption_map.keys()),
                    format_func=lambda key: assumption_map[key],
                )
                finding = st.text_area(
                    "Finding",
                    placeholder="What did the research or experiment show?",
                )
                source = st.text_input(
                    "Source",
                    placeholder="Interview, survey, article, or experiment",
                )
                outcome = st.selectbox("Outcome", OUTCOMES)

                save_evidence = st.form_submit_button(
                    "Save evidence",
                    type="primary",
                )

            if save_evidence:
                if finding.strip() and source.strip():
                    run_query("""
                        INSERT INTO evidence
                        (assumption_id, finding, source, outcome)
                        VALUES (?, ?, ?, ?)
                    """, (
                        selected_assumption,
                        finding.strip(),
                        source.strip(),
                        outcome,
                    ))
                    st.success("Evidence recorded.")
                    st.rerun()
                else:
                    st.warning("Enter both a finding and its source.")

    st.markdown(
        '<div class="section-title">Evidence library</div>',
        unsafe_allow_html=True,
    )

    if evidence_records:
        for e_id, a_id, finding, source, outcome, created, assumption, idea in evidence_records:
            with st.container(border=True):
                st.caption(f"{idea} · {created}")

                st.markdown(f"**{finding}**")
                st.write(f"Source: {source}")

                if outcome == "Supports":
                    st.success("Outcome: Supports")
                elif outcome == "Contradicts":
                    st.warning("Outcome: Contradicts")
                else:
                    st.info("Outcome: Inconclusive")

                st.caption(f"Linked assumption: {assumption}")
    else:
        st.info("No evidence records yet. Add your first one above.")


# --------------------------------------------------
# 11. FOOTER
# --------------------------------------------------
st.divider()
st.caption(
    "AssumptionOS · Make uncertainty visible. "
    "Test assumptions. Learn from evidence."
)
