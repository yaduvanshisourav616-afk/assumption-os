
import sqlite3
import streamlit as st

# 1. Configure the page once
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


# 2. Connect to the SQLite database
def get_connection():
    return sqlite3.connect(DB_NAME, timeout=10)


# 3. Create database tables
def initialize_database():
    with get_connection() as conn:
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


initialize_database()


# 4. Application heading
st.title("💡 AssumptionOS")
st.write(
    "Your workspace for testing ideas, tracking assumptions, "
    "and making evidence-based decisions."
)

st.divider()


# 5. Create a new idea
st.header("🚀 Create a Startup Idea")

with st.form("idea_form"):
    idea_name = st.text_input(
        "What is your startup idea?",
        placeholder="Example: Smart Water Bottle"
    )

    problem = st.text_area(
        "What problem does it solve?",
        placeholder="Describe the problem your idea solves..."
    )

    save_idea = st.form_submit_button("Save Idea")

if save_idea:
    if idea_name.strip() and problem.strip():
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO ideas (idea_name, problem) VALUES (?, ?)",
                (idea_name.strip(), problem.strip())
            )

        st.success("Idea saved successfully!")
        st.rerun()
    else:
        st.warning("Please fill in both fields.")


# 6. Load saved ideas
with get_connection() as conn:
    ideas = conn.execute("""
        SELECT id, idea_name, problem
        FROM ideas
        ORDER BY id DESC
    """).fetchall()


# 7. Add an assumption to an idea
st.divider()
st.header("🧪 Track Your Assumptions")

if ideas:
    idea_lookup = {
        idea[0]: idea[1]
        for idea in ideas
    }

    with st.form("assumption_form"):
        selected_idea_id = st.selectbox(
            "Choose the idea",
            options=list(idea_lookup.keys()),
            format_func=lambda idea_id: idea_lookup[idea_id]
        )

        assumption_text = st.text_area(
            "What must be true for this idea to succeed?",
            placeholder=(
                "Example: Colleges will pay for software "
                "that helps reduce electricity waste."
            )
        )

        risk_level = st.selectbox(
            "Risk level",
            RISK_LEVELS,
            index=1
        )

        add_assumption = st.form_submit_button("Add Assumption")

    if add_assumption:
        if assumption_text.strip():
            with get_connection() as conn:
                conn.execute("""
                    INSERT INTO assumptions
                    (idea_id, assumption_text, risk_level, status)
                    VALUES (?, ?, ?, ?)
                """, (
                    selected_idea_id,
                    assumption_text.strip(),
                    risk_level,
                    "Untested"
                ))

            st.success("Assumption added successfully!")
            st.rerun()
        else:
            st.warning("Please write an assumption.")

else:
    st.info("Save your first idea before adding assumptions.")


# 8. Display saved ideas and their assumptions
st.divider()
st.header("📚 Your Workspace")

if not ideas:
    st.info("No ideas saved yet. Create your first idea above.")

for idea_id, name, problem in ideas:
    with st.container(border=True):
        st.subheader(name)
        st.write("**Problem:**", problem)
        st.caption(f"Idea ID: {idea_id}")

        with get_connection() as conn:
            assumptions = conn.execute("""
                SELECT id, assumption_text, risk_level, status
                FROM assumptions
                WHERE idea_id = ?
                ORDER BY id DESC
            """, (idea_id,)).fetchall()

        st.markdown("#### Assumptions")

        if not assumptions:
            st.write("No assumptions added to this idea yet.")

        for assumption_id, text, risk, status in assumptions:
            with st.expander(text):
                st.write("**Current risk:**", risk)
                st.write("**Current status:**", status)

                with st.form(f"update_{assumption_id}"):
                    new_risk = st.selectbox(
                        "Update risk level",
                        RISK_LEVELS,
                        index=RISK_LEVELS.index(risk),
                        key=f"risk_{assumption_id}"
                    )

                    new_status = st.selectbox(
                        "Update status",
                        STATUSES,
                        index=STATUSES.index(status),
                        key=f"status_{assumption_id}"
                    )

                    update_assumption = st.form_submit_button(
                        "Save Changes"
                    )

                if update_assumption:
                    with get_connection() as conn:
                        conn.execute("""
                            UPDATE assumptions
                            SET risk_level = ?, status = ?
                            WHERE id = ? AND idea_id = ?
                        """, (
                            new_risk,
                            new_status,
                            assumption_id,
                            idea_id
                        ))

                    st.success("Assumption updated!")
                    st.rerun()

st.divider()
st.caption(
    "AssumptionOS | Track assumptions. Collect evidence. "
    "Make better decisions."
)
