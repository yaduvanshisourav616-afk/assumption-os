
import sqlite3
from contextlib import contextmanager

import streamlit as st

st.set_page_config(
    page_title="AssumptionOS",
    page_icon="💡",
    layout="wide"
)

DB_NAME = "assumptionos.db"

RISK_LEVELS = ["Low", "Medium", "High"]
STATUSES = [
    "Untested",
    "Needs Evidence",
    "Testing",
    "Validated"
]
EVIDENCE_OUTCOMES = [
    "Supports",
    "Contradicts",
    "Inconclusive"
]


# Database connection: commit changes and always close
@contextmanager
def db_connection():
    conn = sqlite3.connect(DB_NAME, timeout=10)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# Create tables, including the new evidence table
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


initialize_database()

st.title("💡 AssumptionOS")
st.write(
    "Test ideas, track assumptions, record evidence, "
    "and make better-informed decisions."
)
st.divider()


# Create an idea
st.header("🚀 Create a Startup Idea")

with st.form("idea_form"):
    idea_name = st.text_input(
        "What is your startup idea?",
        placeholder="Example: Smart Water Bottle"
    )
    problem = st.text_area(
        "What problem does it solve?",
        placeholder="Describe the problem..."
    )
    save_idea = st.form_submit_button("Save Idea")

if save_idea:
    if idea_name.strip() and problem.strip():
        with db_connection() as conn:
            conn.execute(
                "INSERT INTO ideas (idea_name, problem) VALUES (?, ?)",
                (idea_name.strip(), problem.strip())
            )
        st.success("Idea saved!")
        st.rerun()
    else:
        st.warning("Please fill in both fields.")


# Load ideas
with db_connection() as conn:
    ideas = conn.execute("""
        SELECT id, idea_name, problem
        FROM ideas ORDER BY id DESC
    """).fetchall()


# Add an assumption
st.divider()
st.header("🧪 Track Assumptions")

if ideas:
    idea_names = {row[0]: row[1] for row in ideas}

    with st.form("assumption_form"):
        selected_idea = st.selectbox(
            "Choose an idea",
            options=list(idea_names.keys()),
            format_func=lambda key: idea_names[key]
        )
        assumption_text = st.text_area(
            "What must be true for this idea to succeed?"
        )
        risk = st.selectbox("Risk level", RISK_LEVELS, index=1)
        add_assumption = st.form_submit_button("Add Assumption")

    if add_assumption:
        if assumption_text.strip():
            with db_connection() as conn:
                conn.execute("""
                    INSERT INTO assumptions
                    (idea_id, assumption_text, risk_level, status)
                    VALUES (?, ?, ?, 'Untested')
                """, (
                    selected_idea,
                    assumption_text.strip(),
                    risk
                ))
            st.success("Assumption saved!")
            st.rerun()
        else:
            st.warning("Please enter an assumption.")
else:
    st.info("Create an idea before adding assumptions.")


# Load assumptions for the evidence form
with db_connection() as conn:
    assumptions = conn.execute("""
        SELECT a.id, a.assumption_text, i.idea_name
        FROM assumptions a
        JOIN ideas i ON i.id = a.idea_id
        ORDER BY a.id DESC
    """).fetchall()


# NEW FEATURE: Evidence Tracking
st.divider()
st.header("🔎 Record Evidence")

if assumptions:
    assumption_labels = {
        row[0]: f"{row[2]} — {row[1]}"
        for row in assumptions
    }

    with st.form("evidence_form"):
        selected_assumption = st.selectbox(
            "Which assumption does this evidence relate to?",
            options=list(assumption_labels.keys()),
            format_func=lambda key: assumption_labels[key]
        )

        finding = st.text_area(
            "What did you discover?",
            placeholder=(
                "Example: In 5 interviews, 3 college staff "
                "said energy monitoring is a problem."
            )
        )

        source = st.text_input(
            "Evidence source",
            placeholder="Example: 5 interviews conducted on 28 Dec"
        )

        outcome = st.selectbox(
            "What does the evidence suggest?",
            EVIDENCE_OUTCOMES
        )

        save_evidence = st.form_submit_button("Save Evidence")

    if save_evidence:
        if finding.strip() and source.strip():
            with db_connection() as conn:
                conn.execute("""
                    INSERT INTO evidence
                    (assumption_id, finding, source, outcome)
                    VALUES (?, ?, ?, ?)
                """, (
                    selected_assumption,
                    finding.strip(),
                    source.strip(),
                    outcome
                ))

            st.success("Evidence saved!")
            st.rerun()
        else:
            st.warning(
                "Please enter both the finding and its source."
            )
else:
    st.info("Add an assumption before recording evidence.")


# Display ideas, assumptions, and their evidence
st.divider()
st.header("📚 Your Workspace")

if not ideas:
    st.info("No ideas saved yet.")

for idea_id, name, problem in ideas:
    with st.container(border=True):
        st.subheader(name)
        st.write("**Problem:**", problem)
        st.caption(f"Idea ID: {idea_id}")

        with db_connection() as conn:
            saved_assumptions = conn.execute("""
                SELECT id, assumption_text, risk_level, status
                FROM assumptions
                WHERE idea_id = ?
                ORDER BY id DESC
            """, (idea_id,)).fetchall()

        for a_id, a_text, a_risk, a_status in saved_assumptions:
            with st.expander(f"Assumption: {a_text}"):
                st.write("**Risk:**", a_risk)
                st.write("**Status:**", a_status)

                with st.form(f"update_{a_id}"):
                    new_risk = st.selectbox(
                        "Risk level",
                        RISK_LEVELS,
                        index=RISK_LEVELS.index(a_risk),
                        key=f"risk_{a_id}"
                    )
                    new_status = st.selectbox(
                        "Testing status",
                        STATUSES,
                        index=STATUSES.index(a_status),
                        key=f"status_{a_id}"
                    )
                    update = st.form_submit_button("Save Changes")

                if update:
                    with db_connection() as conn:
                        conn.execute("""
                            UPDATE assumptions
                            SET risk_level = ?, status = ?
                            WHERE id = ?
                        """, (new_risk, new_status, a_id))
                    st.success("Assumption updated!")
                    st.rerun()

                with db_connection() as conn:
                    records = conn.execute("""
                        SELECT finding, source, outcome, created_at
                        FROM evidence
                        WHERE assumption_id = ?
                        ORDER BY id DESC
                    """, (a_id,)).fetchall()

                st.markdown("#### Evidence Records")

                if not records:
                    st.caption("No evidence recorded yet.")

                for finding, source, outcome, created_at in records:
                    st.markdown(f"**Outcome:** {outcome}")
                    st.write(f"**Finding:** {finding}")
                    st.write(f"**Source:** {source}")
                    st.caption(f"Recorded: {created_at}")
                    st.divider()

st.caption("AssumptionOS | Ideas → Assumptions → Evidence")
