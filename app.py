
import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import re

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = str(
    BASE_DIR / "Processed_Data" /
    "Gies_Academic_Intelligence.db"
)

st.set_page_config(
    page_title="Gies Academic Intelligence",
    page_icon="📊",
    layout="wide"
)


# =====================================================
# DATABASE FUNCTIONS
# =====================================================

@st.cache_data
def load_table(table_name):

    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(
            f'SELECT * FROM "{table_name}"',
            conn
        )


@st.cache_data
def get_tables():

    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query("""
            SELECT name
            FROM sqlite_master
            WHERE type='table'
            ORDER BY name
        """, conn)["name"].tolist()


def find_column(df, candidates):

    for candidate in candidates:
        for col in df.columns:
            if col.lower() == candidate.lower():
                return col

    return None


# =====================================================
# ACADEMIC CHATBOT SQL PROCESSING
# =====================================================

def academic_assistant(question, previous_question=None):

    q = re.sub(r"[^a-z0-9%]+", " ", question.lower()).strip()

    # Resolve conversational follow-ups
    if previous_question:

        previous = re.sub(
            r"[^a-z0-9%]+", " ",
            previous_question.lower()
        ).strip()

        topics = {
            "dfw": ["dfw", "failure rate"],
            "gpa": ["gpa", "grade point"],
            "retention": ["retention"],
            "enrollment scenarios": ["scenario", "high growth"],
            "resource planning": ["resource", "capacity"],
            "forecast models": ["forecast model", "model accuracy"],
            "historical enrollment": ["enrollment", "historical"]
        }

        current_topic = next(
            (topic for topic, words in topics.items()
             if any(word in q for word in words)),
            None
        )

        previous_topic = next(
            (topic for topic, words in topics.items()
             if any(word in previous for word in words)),
            None
        )

        if current_topic is None and previous_topic:
            q = previous_topic + " " + q

        # Preserve the resolved topic for another follow-up
        st.session_state.last_question = q

    year_match = re.search(r"\b20\d{2}\b", q)
    year = int(year_match.group()) if year_match else None

    compare = any(x in q for x in [
        "compare", "comparison", "across", "versus",
        " vs ", "difference", "highest and lowest",
        "lowest and highest", "both"
    ])

    lowest = any(x in q.split() for x in [
        "lowest", "minimum", "min", "least", "smallest"
    ])

    highest = any(x in q.split() for x in [
        "highest", "maximum", "max", "best", "largest"
    ])

    explain = any(x in q.split() for x in [
        "why", "explain", "reason", "trend", "trends"
    ])

    table = None
    query = None
    params = ()

    # --------------------------------------------------
    # 1. COLLEGE ENROLLMENT COMPARISON
    # --------------------------------------------------

    if (
        ("college" in q and "enrollment" in q)
        or "enrollment across colleges" in q
        or "compare colleges" in q
    ):

        table = "college_enrollment"

        query = """
            SELECT College,
                   SUM(Enrollment) AS Enrollment
            FROM college_enrollment
            WHERE Term = (
                SELECT MAX(Term) FROM college_enrollment
            )
            GROUP BY College
            ORDER BY Enrollment DESC
        """

    # --------------------------------------------------
    # 2. ENROLLMENT SCENARIO ANALYSIS
    # --------------------------------------------------

    elif any(x in q for x in [
        "scenario", "high growth", "declining",
        "moderate growth", "stable growth"
    ]):

        table = "enrollment_scenarios"

        query = """
            SELECT *
            FROM enrollment_scenarios
        """

        if year:
            query += " WHERE Year = ?"
            params = (year,)

        query += " ORDER BY Year"

    # --------------------------------------------------
    # 3. FORECAST MODEL ACCURACY
    # --------------------------------------------------

    elif any(x in q for x in [
        "model accuracy", "model comparison",
        "compare forecast models", "forecast model"
    ]):

        table = "model_comparison"

        query = """
            SELECT *
            FROM model_comparison
            ORDER BY RMSE ASC
        """

    # --------------------------------------------------
    # 4. RESOURCE PLANNING
    # --------------------------------------------------

    elif any(x in q for x in [
        "resource", "capacity", "additional sections",
        "required sections", "sections required"
    ]):

        table = "resource_planning"

        query = """
            SELECT *
            FROM resource_planning
        """

        if year:
            query += " WHERE Year = ?"
            params = (year,)

        query += " ORDER BY Year, Scenario"

    # --------------------------------------------------
    # 5. HISTORICAL ENROLLMENT AND TRENDS
    # --------------------------------------------------

    elif any(x in q for x in [
        "historical", "enrollment trend",
        "enrollment trends", "enrollment growth",
        "growth trend"
    ]):

        table = "historical_enrollment"

        query = """
            SELECT Year, College, Enrollment
            FROM historical_enrollment
            WHERE College LIKE '%Gies%'
            ORDER BY Year
        """

    # --------------------------------------------------
    # 6. FORECASTED ENROLLMENT
    # --------------------------------------------------

    elif "forecast" in q or "predicted enrollment" in q:

        table = "enrollment_forecast"

        query = """
            SELECT *
            FROM enrollment_forecast
        """

        if year:
            query += " WHERE Year = ?"
            params = (year,)

        query += " ORDER BY Year"

    # --------------------------------------------------
    # 7. STUDENT RETENTION
    # --------------------------------------------------

    elif "retention" in q:

        table = "student_retention"

        if compare or (highest and lowest):
            query = """
                SELECT *
                FROM student_retention
                ORDER BY Retention_Rate DESC
            """

        elif lowest:
            query = """
                SELECT *
                FROM student_retention
                ORDER BY Retention_Rate ASC
                LIMIT 1
            """

        elif highest:
            query = """
                SELECT *
                FROM student_retention
                ORDER BY Retention_Rate DESC
                LIMIT 1
            """

        elif year:
            query = """
                SELECT *
                FROM student_retention
                WHERE Cohort_Year = ?
            """
            params = (year,)

        else:
            query = """
                SELECT *
                FROM student_retention
                ORDER BY Cohort_Year
            """

    # --------------------------------------------------
    # 8. DEPARTMENT GPA
    # --------------------------------------------------

    elif "gpa" in q or "grade point" in q:

        table = "department_performance"

        if compare or (highest and lowest):
            query = """
                SELECT *
                FROM department_performance
                ORDER BY Average_GPA DESC
            """

        elif lowest:
            query = """
                SELECT *
                FROM department_performance
                ORDER BY Average_GPA ASC
                LIMIT 1
            """

        else:
            query = """
                SELECT *
                FROM department_performance
                ORDER BY Average_GPA DESC
                LIMIT 1
            """

    # --------------------------------------------------
    # 9. DFW ANALYSIS
    # --------------------------------------------------

    elif "dfw" in q or "failure rate" in q:

        table = "department_performance"

        if compare or explain or (highest and lowest):
            query = """
                SELECT *
                FROM department_performance
                ORDER BY "DFW_Rate (%)" DESC
            """

        elif lowest:
            query = """
                SELECT *
                FROM department_performance
                ORDER BY "DFW_Rate (%)" ASC
                LIMIT 1
            """

        else:
            query = """
                SELECT *
                FROM department_performance
                ORDER BY "DFW_Rate (%)" DESC
                LIMIT 1
            """

    # --------------------------------------------------
    # 10. DEGREES AWARDED
    # --------------------------------------------------

    elif "degree" in q or "graduation" in q:

        table = "degrees_awarded"

        query = """
            SELECT *
            FROM degrees_awarded
            ORDER BY Academic_Year, Degree_Level
        """

    # --------------------------------------------------
    # 11. FIRST GENERATION
    # --------------------------------------------------

    elif "first generation" in q or "first gen" in q:

        table = "student_population"

        query = """
            SELECT *
            FROM student_population
            WHERE Metric LIKE '%First Generation%'
        """

    # --------------------------------------------------
    # 12. STUDENT POPULATION
    # --------------------------------------------------

    elif "student population" in q:

        table = "student_population"

        query = "SELECT * FROM student_population"

    # --------------------------------------------------
    # 13. STUDENT LEVEL
    # --------------------------------------------------

    elif any(x in q for x in [
        "undergraduate", "graduate",
        "professional", "student level"
    ]):

        table = "student_level"

        query = """
            SELECT *
            FROM student_level
            ORDER BY Enrollment DESC
        """

    # --------------------------------------------------
    # 14. FULL-TIME / PART-TIME
    # --------------------------------------------------

    elif any(x in q for x in [
        "full time", "part time"
    ]):

        table = "full_time_status"

        query = """
            SELECT *
            FROM full_time_status
            ORDER BY Enrollment DESC
        """

    # --------------------------------------------------
    # 15. COURSE PERFORMANCE
    # --------------------------------------------------

    elif "course" in q or "subject" in q:

        table = "course_performance"

        query = """
            SELECT *
            FROM course_performance
            ORDER BY "DFW_Rate (%)" DESC
            LIMIT 20
        """

    else:

        return (
            "I could not identify that academic question. "
            "Please ask about enrollment, colleges, forecasting, "
            "retention, GPA, DFW, degrees, courses or resources.",
            pd.DataFrame(),
            None
        )

    # --------------------------------------------------
    # EXECUTE SQL
    # --------------------------------------------------

    try:

        with sqlite3.connect(DB_PATH) as conn:

            result = pd.read_sql_query(
                query,
                conn,
                params=params
            )

        if result.empty:
            return (
                "No matching academic records were found.",
                result,
                table
            )

        answer = ""

        # --------------------------------------------------
        # GPA ANSWERS
        # --------------------------------------------------

        if table == "department_performance" and "gpa" in q:

            top = result.iloc[0]
            bottom = result.iloc[-1]

            if compare or (highest and lowest):

                answer = (
                    f"Highest GPA: {top['Course Subject']} "
                    f"({top['Average_GPA']:.2f}). "
                    f"Lowest GPA: {bottom['Course Subject']} "
                    f"({bottom['Average_GPA']:.2f}). "
                    f"Difference: "
                    f"{top['Average_GPA'] - bottom['Average_GPA']:.2f} points."
                )

            elif lowest:

                answer = (
                    f"The department with the lowest GPA is "
                    f"{top['Course Subject']}, at "
                    f"{top['Average_GPA']:.2f}."
                )

            else:

                answer = (
                    f"The department with the highest GPA is "
                    f"{top['Course Subject']}, at "
                    f"{top['Average_GPA']:.2f}."
                )

            result = result[
                ["Course Subject", "Average_GPA", "Total_Students"]
            ]

        # --------------------------------------------------
        # DFW ANSWERS
        # --------------------------------------------------

        elif table == "department_performance" and "dfw" in q:

            top = result.iloc[0]
            bottom = result.iloc[-1]

            if compare:

                answer = (
                    f"DFW comparison across {len(result)} departments. "
                    f"Highest: {top['Course Subject']} "
                    f"({top['DFW_Rate (%)']:.2f}%). "
                    f"Lowest: {bottom['Course Subject']} "
                    f"({bottom['DFW_Rate (%)']:.2f}%). "
                    f"Difference: "
                    f"{top['DFW_Rate (%)'] - bottom['DFW_Rate (%)']:.2f} "
                    f"percentage points."
                )

            elif explain:

                answer = (
                    f"{top['Course Subject']} has the highest DFW rate "
                    f"at {top['DFW_Rate (%)']:.2f}%. "
                    f"It recorded {int(top['DFW_Count'])} DFW outcomes "
                    f"among {int(top['Total_Students'])} students. "
                    f"The database does not establish the underlying causes."
                )

            elif lowest:

                answer = (
                    f"The department with the lowest DFW rate is "
                    f"{top['Course Subject']}, at "
                    f"{top['DFW_Rate (%)']:.2f}%."
                )

            else:

                answer = (
                    f"The department with the highest DFW rate is "
                    f"{top['Course Subject']}, at "
                    f"{top['DFW_Rate (%)']:.2f}%."
                )

            result = result[[
                "Course Subject", "Total_Students",
                "DFW_Count", "DFW_Rate (%)"
            ]]

        # --------------------------------------------------
        # RETENTION ANSWERS
        # --------------------------------------------------

        elif table == "student_retention":

            top = result.iloc[0]
            bottom = result.iloc[-1]

            if compare or (highest and lowest):

                answer = (
                    f"Highest retention: {top['Retention_Rate']:.2f}% "
                    f"for the {int(top['Cohort_Year'])} cohort. "
                    f"Lowest retention: {bottom['Retention_Rate']:.2f}% "
                    f"for the {int(bottom['Cohort_Year'])} cohort. "
                    f"Difference: "
                    f"{top['Retention_Rate'] - bottom['Retention_Rate']:.2f} "
                    f"percentage points."
                )

            elif lowest:

                answer = (
                    f"The lowest retention rate is "
                    f"{top['Retention_Rate']:.2f}% for the "
                    f"{int(top['Cohort_Year'])} cohort."
                )

            elif highest:

                answer = (
                    f"The highest retention rate is "
                    f"{top['Retention_Rate']:.2f}% for the "
                    f"{int(top['Cohort_Year'])} cohort."
                )

            else:

                answer = (
                    f"Retention records show {len(result)} cohorts. "
                    f"The latest available cohort is "
                    f"{int(bottom['Cohort_Year'])}, with a retention rate "
                    f"of {bottom['Retention_Rate']:.2f}%."
                )

            result = result[[
                "Cohort_Year", "Retention_Rate",
                "Students_Retained", "Cohort_Size"
            ]]

        # --------------------------------------------------
        # COLLEGE ENROLLMENT
        # --------------------------------------------------

        elif table == "college_enrollment":

            top = result.iloc[0]
            bottom = result.iloc[-1]

            answer = (
                f"Enrollment comparison across {len(result)} colleges. "
                f"Highest: {top['College']} "
                f"({int(top['Enrollment']):,}). "
                f"Lowest: {bottom['College']} "
                f"({int(bottom['Enrollment']):,})."
            )

        # --------------------------------------------------
        # HISTORICAL ENROLLMENT TRENDS
        # --------------------------------------------------

        elif table == "historical_enrollment":

            first = result.iloc[0]
            last = result.iloc[-1]

            change = int(last["Enrollment"]) - int(first["Enrollment"])

            growth = (
                change / int(first["Enrollment"]) * 100
                if int(first["Enrollment"]) != 0 else 0
            )

            if len(result) > 1:

                answer = (
                    f"Gies enrollment changed from "
                    f"{int(first['Enrollment']):,} in {int(first['Year'])} "
                    f"to {int(last['Enrollment']):,} in "
                    f"{int(last['Year'])}. "
                    f"Net change: {change:+,} students "
                    f"({growth:+.2f}%)."
                )

            else:

                answer = (
                    f"Gies enrollment in {int(last['Year'])} "
                    f"was {int(last['Enrollment']):,}."
                )

        # --------------------------------------------------
        # ENROLLMENT SCENARIOS
        # --------------------------------------------------

        elif table == "enrollment_scenarios":

            if compare:

                row = result.iloc[-1]

                answer = (
                    f"Enrollment scenario comparison for {int(row['Year'])}: "
                    f"Declining: {int(row['Declining (-2%)']):,}; "
                    f"Stable: {int(row['Stable (0%)']):,}; "
                    f"Moderate: {int(row['Moderate (3%)']):,}; "
                    f"High Growth: {int(row['High Growth (5%)']):,}."
                )

            else:

                row = result.iloc[-1]

                answer = (
                    f"For {int(row['Year'])}, projected enrollment is "
                    f"{int(row['High Growth (5%)']):,} under high growth "
                    f"and {int(row['Stable (0%)']):,} under the stable scenario."
                )

        # --------------------------------------------------
        # FORECAST MODEL COMPARISON
        # --------------------------------------------------

        elif table == "model_comparison":

            best = result.iloc[0]

            answer = (
                f"{best['Model']} has the lowest RMSE "
                f"({best['RMSE']:.2f}) among the evaluated models. "
                f"Lower MAE, RMSE and MAPE generally indicate better "
                f"forecast accuracy."
            )

        # --------------------------------------------------
        # FORECAST OUTPUT
        # --------------------------------------------------

        elif table == "enrollment_forecast":

            row = result.iloc[-1]

            answer = (
                f"The forecast for {int(row['Year'])} is "
                f"{int(row['Predicted_Enrollment']):,} students "
                f"using {row['Model']}."
            )

        # --------------------------------------------------
        # RESOURCE PLANNING
        # --------------------------------------------------

        elif table == "resource_planning":

            answer = (
                f"Found {len(result)} resource-planning records "
                f"for the requested period."
            )

        # --------------------------------------------------
        # GENERAL ANSWERS
        # --------------------------------------------------

        else:

            answer = (
                f"I found {len(result)} academic records "
                f"in the {table} table."
            )

        return answer, result, table

    except Exception as error:

        return (
            f"Database query error: {error}",
            pd.DataFrame(),
            table
        )



# =====================================================
# LOAD DATABASE
# =====================================================

tables = get_tables()

historical = load_table("historical_enrollment")
forecast = load_table("enrollment_forecast")
scenarios = load_table("enrollment_scenarios")
departments = load_table("department_performance")
retention = load_table("student_retention")
degrees = load_table("degrees_awarded")
population = load_table("student_population")


# =====================================================
# SIDEBAR NAVIGATION
# =====================================================

st.sidebar.title("Gies Academic Intelligence")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard Overview",
        "Enrollment Analytics",
        "Forecasting",
        "Academic Performance",
        "Retention and Degrees",
        "Student Population",
        "Data Explorer",
        "Academic Chatbot"
    ]
)

st.title("Gies Academic Intelligence")
st.caption("University of Illinois | Academic Business Analytics")


# =====================================================
# 1. DASHBOARD OVERVIEW
# =====================================================

if page == "Dashboard Overview":

    st.subheader("Academic Performance Overview")

    gies = historical[
        historical["College"].astype(str)
        .str.contains("Gies", case=False, na=False)
    ].copy()

    gies = gies.sort_values("Year")

    if not gies.empty:

        latest = gies.iloc[-1]

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Latest Gies Enrollment",
            f"{int(latest['Enrollment']):,}"
        )

        c2.metric(
            "Latest Academic Year",
            int(latest["Year"])
        )

        c3.metric(
            "Departments Analyzed",
            len(departments)
        )

        c4.metric(
            "SQL Tables",
            len(tables)
        )

        fig = px.line(
            gies,
            x="Year",
            y="Enrollment",
            markers=True,
            title="Historical Gies Enrollment"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Department Performance")

    st.dataframe(
        departments,
        use_container_width=True
    )


# =====================================================
# 2. ENROLLMENT ANALYTICS
# =====================================================

elif page == "Enrollment Analytics":

    st.subheader("Historical Enrollment")

    colleges = sorted(
        historical["College"].dropna().unique()
    )

    selected = st.selectbox(
        "Select College",
        colleges
    )

    filtered = historical[
        historical["College"] == selected
    ].sort_values("Year")

    fig = px.line(
        filtered,
        x="Year",
        y="Enrollment",
        markers=True,
        title=f"Enrollment Trend: {selected}"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        filtered,
        use_container_width=True
    )


# =====================================================
# 3. FORECASTING
# =====================================================

elif page == "Forecasting":

    st.subheader("Enrollment Forecasting")

    st.dataframe(
        forecast,
        use_container_width=True
    )

    st.subheader("Enrollment Growth Scenarios")

    scenario_columns = [
        c for c in scenarios.columns if c != "Year"
    ]

    selected_scenarios = st.multiselect(
        "Select scenarios",
        scenario_columns,
        default=scenario_columns
    )

    if selected_scenarios:

        chart_data = scenarios[
            ["Year"] + selected_scenarios
        ].melt(
            id_vars="Year",
            var_name="Scenario",
            value_name="Enrollment"
        )

        fig = px.line(
            chart_data,
            x="Year",
            y="Enrollment",
            color="Scenario",
            markers=True,
            title="Enrollment Scenario Comparison"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        scenarios,
        use_container_width=True
    )


# =====================================================
# 4. ACADEMIC PERFORMANCE
# =====================================================

elif page == "Academic Performance":

    st.subheader("Department Performance")

    st.dataframe(
        departments,
        use_container_width=True
    )

    fig = px.bar(
        departments,
        x="Course Subject",
        y="Average_GPA",
        title="Average GPA by Department",
        text_auto=True
    )

    st.plotly_chart(fig, use_container_width=True)

    fig = px.bar(
        departments,
        x="Course Subject",
        y="DFW_Rate (%)",
        title="DFW Rate by Department",
        text_auto=True
    )

    st.plotly_chart(fig, use_container_width=True)


# =====================================================
# 5. RETENTION AND DEGREES
# =====================================================

elif page == "Retention and Degrees":

    st.subheader("Student Retention")

    st.dataframe(
        retention,
        use_container_width=True
    )

    st.subheader("Degrees Awarded")

    st.dataframe(
        degrees,
        use_container_width=True
    )


# =====================================================
# 6. STUDENT POPULATION
# =====================================================

elif page == "Student Population":

    st.subheader("Student Population Indicators")

    st.dataframe(
        population,
        use_container_width=True
    )

    student_level = load_table("student_level")

    st.subheader("Enrollment by Student Level")

    fig = px.bar(
        student_level,
        x="Student_Level",
        y="Enrollment",
        color="Student_Level",
        title="Student Enrollment Composition"
    )

    st.plotly_chart(fig, use_container_width=True)


# =====================================================
# 7. DATA EXPLORER
# =====================================================

elif page == "Data Explorer":

    st.subheader("Explore Academic Database")

    selected_table = st.selectbox(
        "Choose a database table",
        tables
    )

    selected_data = load_table(selected_table)

    st.write("Records:", len(selected_data))
    st.write("Columns:", len(selected_data.columns))

    st.dataframe(
        selected_data,
        use_container_width=True
    )


# =====================================================
# 8. ACADEMIC CHATBOT
# =====================================================

elif page == "Academic Chatbot":

    st.subheader("Gies Academic Assistant")

    st.write(
        "Ask questions about university enrollment, "
        "forecasting, academic performance, retention "
        "and resource planning."
    )

    st.info(
        "This assistant retrieves answers directly "
        "from your academic SQLite database."
    )

    if "chat_history" not in st.session_state:

        st.session_state.chat_history = []

    # Suggested questions

    with st.expander("Example academic questions"):

        st.markdown("""
        - What is the historical Gies enrollment?
        - Which department has the highest GPA?
        - Which department has the highest DFW rate?
        - What is the student retention rate?
        - What is the enrollment under high growth in 2031?
        - Compare forecasting models.
        - How many additional sections are required in 2031?
        - Show undergraduate and graduate enrollment.
        """)

    # Display previous messages

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):

            st.write(message["content"])

            if message["role"] == "assistant":

                if message.get("source"):

                    st.caption(
                        f"Source table: {message['source']}"
                    )

                if message.get("data") is not None:

                    if not message["data"].empty:

                        st.dataframe(
                            message["data"],
                            use_container_width=True
                        )

    # Chat input

    question = st.chat_input(
        "Ask your academic question here..."
    )

    if question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        previous_question = st.session_state.get("last_question")
        answer, result, source = academic_assistant(
            question, previous_question
        )
        st.session_state.last_question = st.session_state.get('last_question', question)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer,
            "data": result,
            "source": source
        })

        st.rerun()

    if st.button("Clear Chat History"):

        st.session_state.chat_history = []

        st.rerun()


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "Gies Academic Intelligence | "
    "Academic Analytics and Decision Support"
)
