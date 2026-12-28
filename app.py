
import streamlit as st

# Configure the application page
st.set_page_config(
    page_title="AssumptionOS",
    page_icon="💡",
    layout="wide"
)

# Main heading
st.title("💡 AssumptionOS")

# Introduction
st.write(
    "Your workspace for testing ideas, "
    "tracking assumptions, and making better decisions."
)

# Add a separator
st.divider()

# Create a section
st.header("Create Your First Idea")

# Input field for the idea name
idea_name = st.text_input(
    "What is your idea?",
    placeholder="Example: Smart Water Bottle"
)

# Input field for the problem
problem = st.text_area(
    "What problem does it solve?",
    placeholder="Describe the problem your idea solves..."
)

# Button to submit the idea
if st.button("Analyze My Idea"):
    if idea_name.strip() and problem.strip():
        st.success("Your idea has been entered successfully!")

        st.subheader("Your Idea")
        st.write("**Idea name:**", idea_name)
        st.write("**Problem:**", problem)

    else:
        st.warning("Please enter both your idea and the problem.")

import streamlit as st
import sqlite3

# 1. Configure the application
st.set_page_config(
    page_title="AssumptionOS",
    page_icon="💡"
)

# 2. Connect to the database
conn = sqlite3.connect("assumptionos.db")
cursor = conn.cursor()

# 3. Create a table if it does not exist
cursor.execute("""
    CREATE TABLE IF NOT EXISTS ideas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        idea_name TEXT NOT NULL,
        problem TEXT NOT NULL
    )
""")

conn.commit()

# 4. Display the application
st.title("💡 AssumptionOS")
st.write("Your workspace for testing startup ideas.")

st.divider()

# 5. Collect user input
st.header("Create a Startup Idea")

with st.form("idea_form"):
    idea_name = st.text_input(
        "What is your startup idea?",
        placeholder="Example: Smart Water Bottle"
    )

    problem = st.text_area(
        "What problem does it solve?",
        placeholder="Describe the problem..."
    )

    submitted = st.form_submit_button("Save Idea")

# 6. Save the idea to SQLite
if submitted:
    if idea_name.strip() and problem.strip():
        cursor.execute(
            "INSERT INTO ideas (idea_name, problem) VALUES (?, ?)",
            (idea_name.strip(), problem.strip())
        )

        conn.commit()
        st.success("Your idea has been saved permanently!")
    else:
        st.warning("Please fill in both fields.")

# 7. Display all saved ideas
st.divider()
st.header("Your Saved Ideas")

cursor.execute(
    "SELECT id, idea_name, problem FROM ideas ORDER BY id DESC"
)

saved_ideas = cursor.fetchall()

if saved_ideas:
    for idea in saved_ideas:
        with st.container(border=True):
            st.subheader(idea[1])
            st.write("**Problem:**", idea[2])
            st.caption(f"Idea ID: {idea[0]}")
else:
    st.info("No ideas saved yet. Add your first idea above.")

# 8. Close the database connection
conn.close()
