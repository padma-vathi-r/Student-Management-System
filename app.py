"""
Student Management System: Streamlit frontend, Part 2 (Advanced)

The Part 1 app, extended for the Part 2 FastAPI backend:
    B1. Browse with filters      GET    /students?course=AI&min_age=20&max_age=25
    B2. Pagination               GET    /students?skip=0&limit=5
    B3. Search by name           GET    /students/search?name=ar
    B4. Statistics dashboard     GET    /students/stats
    B5. Course dropdown          (course names come from /students/stats)
    B6. Show the API's 400s      duplicate email, blank name/course
    B7. Delete all students      DELETE /students   (with a confirmation)

Run it with TWO terminals, both with the venv active:
    terminal 1, in the folder with main.py:   uvicorn main:app --reload
    terminal 2, in the folder with app.py:    streamlit run app.py
"""

import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
def call_api(method, path, payload=None, params=None):
    """Send one request to the API and return the response.

    New in Part 2: params is a dict of QUERY parameters. requests builds the
    "?key=value&..." part of the URL for you, and escapes spaces etc.:
        call_api("GET", "/students", params={"course": "Data Science"})
        → GET /students?course=Data+Science
    """
    try:
        return requests.request(
            method, API_URL + path, json=payload, params=params, timeout=5
        )
    except requests.exceptions.RequestException:
        st.error(
            f"Can't reach the API at {API_URL}. "
            "Is uvicorn running in another terminal?"
        )
        st.stop()


def show_students(students):
    """Draw a list of students as a table, or a note if the list is empty."""
    if students:
        st.dataframe(students, hide_index=True)
    else:
        st.info("No students match.")


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Student Management", page_icon="🎓", layout="wide")
st.title("🎓 Student Management System")
st.caption(f"Talking to the API at {API_URL}")

tab_browse, tab_search, tab_stats, tab_add, tab_update, tab_delete = st.tabs(
    ["📋 Browse", "🔍 Search", "📊 Stats", "➕ Add", "✏️ Update", "🗑️ Delete"]
)


# ORDER MATTERS: Streamlit runs this file top to bottom on every click.
# The tabs that CHANGE data (add, update, delete) are written first; the
# stats and the Browse table are fetched AFTER them, so they already show
# a change made on this very click. (The order of the tabs on screen comes
# from the st.tabs list above, not from the order of the code.)


# B3. Search by name  →  GET /students/search?name=...
with tab_search:
    with st.form("search_form"):
        text = st.text_input("Name contains", key="search_text")
        submitted = st.form_submit_button("Search")

    if submitted:
        # No "if text is blank" check here: the API already returns 400 for a
        # blank search, so we just show its message.
        response = call_api("GET", "/students/search", params={"name": text})
        if response.ok:
            results = response.json()
            st.write(f"**{len(results)}** found")
            show_students(results)
        else:
            st.error(response.json()["detail"])


# Add a student  →  POST /students   (B6: the API may now say 400 for more reasons)
with tab_add:
    with st.form("add_form"):
        new_id = st.number_input("ID", min_value=1, step=1, key="add_id")
        name = st.text_input("Name", key="add_name")
        age = st.number_input("Age", min_value=0, max_value=120, value=18, step=1, key="add_age")
        course = st.text_input("Course", key="add_course")
        email = st.text_input("Email", key="add_email")
        submitted = st.form_submit_button("Add student")

    if submitted:
        new_student = {"id": new_id, "name": name, "age": age, "course": course, "email": email}
        response = call_api("POST", "/students", new_student)
        if response.ok:
            st.success(f"Added {name} (ID {new_id}).")
        else:
            # 400: duplicate ID, duplicate email, blank name or course
            # 422: invalid data
            st.error(response.json()["detail"])


# Update a student  →  PUT /students/{student_id}
with tab_update:
    update_id = st.number_input("Student ID", min_value=1, step=1, key="update_id")
    response = call_api("GET", f"/students/{update_id}")

    if not response.ok:
        st.warning(response.json()["detail"])
    else:
        current = response.json()
        with st.form("update_form"):
            name = st.text_input("Name", value=current["name"], key=f"update_name_{update_id}")
            age = st.number_input(
                "Age", min_value=0, max_value=120, value=current["age"], step=1,
                key=f"update_age_{update_id}",
            )
            course = st.text_input("Course", value=current["course"], key=f"update_course_{update_id}")
            email = st.text_input("Email", value=current["email"], key=f"update_email_{update_id}")
            submitted = st.form_submit_button("Save changes")

        if submitted:
            changes = {"id": update_id, "name": name, "age": age, "course": course, "email": email}
            response = call_api("PUT", f"/students/{update_id}", changes)
            if response.ok:
                st.success(f"Updated student {update_id}.")
            else:
                st.error(response.json()["detail"])  # 400 email taken / blank, 422 invalid


# Delete one student  →  DELETE /students/{student_id}
# B7. Delete all students  →  DELETE /students
with tab_delete:
    st.subheader("Delete one student")
    delete_id = st.number_input("Student ID", min_value=1, step=1, key="delete_id")
    if st.button("Delete student", key="delete_button"):
        response = call_api("DELETE", f"/students/{delete_id}")
        if response.ok:
            st.success(response.json()["message"])
        else:
            st.error(response.json()["detail"])

    st.divider()

    st.subheader("Delete ALL students")
    st.warning("This empties students.json. It cannot be undone.")
    # The button stays disabled until the box is ticked: a cheap guard
    # against wiping everything with one stray click.
    sure = st.checkbox("Yes, delete all students", key="delete_all_sure")
    if st.button("Delete all", type="primary", disabled=not sure, key="delete_all_button"):
        response = call_api("DELETE", "/students")
        st.success(response.json()["message"])  # "Deleted 8 students"


# The stats are fetched once and shared: the Stats tab draws them, and the
# Browse tab takes its course list from them (B5).
stats = call_api("GET", "/students/stats").json()


# B1 + B2 + B5. Browse with filters and pages  →  GET /students?...
with tab_browse:
    # st.columns puts widgets side by side instead of one under another.
    col_course, col_age, col_size = st.columns([2, 3, 1])

    with col_course:
        # B5. The course names come from the API, not from a list typed here,
        # so a new course shows up in the dropdown as soon as it's added.
        courses = sorted(stats["students_per_course"].keys())
        course = st.selectbox("Course", ["All courses"] + courses, key="browse_course")

    with col_age:
        # A slider with a (low, high) pair as its value gives a range slider
        # and returns a tuple of two numbers.
        min_age, max_age = st.slider("Age range", 18, 100, (18, 100), key="browse_age")

    with col_size:
        page_size = st.selectbox("Per page", [3, 5, 10, 25], index=1, key="browse_size")

    page = st.number_input("Page", min_value=1, step=1, key="browse_page")

    params = {
        "min_age": min_age,
        "max_age": max_age,
        "skip": (page - 1) * page_size,  # page 1 skips 0, page 2 skips page_size, ...
        "limit": page_size,
    }
    if course != "All courses":  # leave course out entirely to get every course
        params["course"] = course

    response = call_api("GET", "/students", params=params)
    if response.ok:
        students = response.json()
        show_students(students)
        if page > 1 and not students:
            st.caption("This page is empty. Go back a page.")
    else:
        st.error(response.json()["detail"])  # 400 bad skip/limit


# B4. Statistics dashboard  →  GET /students/stats
with tab_stats:
    col_total, col_avg, col_courses = st.columns(3)
    col_total.metric("Total students", stats["total_students"])
    col_avg.metric("Average age", stats["average_age"])
    col_courses.metric("Courses", len(stats["students_per_course"]))

    if stats["students_per_course"]:
        # Turn {"AI": 3, "Web Dev": 2} into rows the chart understands:
        # [{"Course": "AI", "Students": 3}, {"Course": "Web Dev", "Students": 2}]
        rows = []
        for course_name, count in stats["students_per_course"].items():
            rows.append({"Course": course_name, "Students": count})
        st.bar_chart(rows, x="Course", y="Students")
    else:
        st.info("No students yet, so there is nothing to chart.")