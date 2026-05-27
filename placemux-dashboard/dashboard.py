import streamlit as st
import pandas as pd
import plotly.express as px
import seaborn as sns
import matplotlib.pyplot as plt

from utils.data_loader import load_assessments, load_placements, load_students

# PAGE CONFIG
st.set_page_config(
    page_title="PLACEMUX Dashboard",
    layout="wide"
)

st.title("PLACEMUX Analytics Dashboard")
st.markdown("A compact dashboard for student progress, assessment performance, and placement trends.")

# LOAD DATA
students = load_students("data/students.csv")
assessments = load_assessments("data/assessments.csv")
placements = load_placements("data/placements.csv")

# SIDEBAR FILTERS
st.sidebar.header("Filters")
college_filter = st.sidebar.selectbox(
    "Select College",
    ["All"] + sorted(students["college"].unique())
)
skill_options = ["All"] + sorted(assessments["skill"].unique())
skill_filter = st.sidebar.multiselect(
    "Select Skill",
    skill_options,
    default=["All"]
)
placement_filter = st.sidebar.selectbox(
    "Placement Status",
    ["All", "Placed", "Not Placed"]
)

filtered_students = students.copy()
if college_filter != "All":
    filtered_students = filtered_students[filtered_students["college"] == college_filter]

filtered_placements = placements[placements["student_id"].isin(filtered_students["student_id"])]
if placement_filter == "Placed":
    filtered_placements = filtered_placements[filtered_placements["placed"] == True]
elif placement_filter == "Not Placed":
    filtered_placements = filtered_placements[filtered_placements["placed"] == False]

filtered_assessments = assessments[assessments["student_id"].isin(filtered_students["student_id"])]
if skill_filter and "All" not in skill_filter:
    filtered_assessments = filtered_assessments[filtered_assessments["skill"].isin(skill_filter)]

# KPI COMPUTATION
total_students = len(filtered_students)
avg_level = filtered_students["current_level"].mean() if total_students > 0 else 0
placed_students = filtered_placements[filtered_placements["placed"] == True]
placement_rate = (len(placed_students) / len(filtered_placements) * 100) if len(filtered_placements) > 0 else 0
interview_rate = (len(filtered_placements[filtered_placements["interview_cleared"] == True]) / len(filtered_placements) * 100) if len(filtered_placements) > 0 else 0

# GLOBAL INSIGHTS
failed_by_skill = assessments[assessments["passed"] == False].groupby("skill").size().reset_index(name="failures")
if not failed_by_skill.empty:
    top_failure_skill = failed_by_skill.sort_values("failures", ascending=False).iloc[0]
else:
    top_failure_skill = None

best_college = students.groupby("college")["current_level"].mean().reset_index()
best_college = best_college.sort_values("current_level", ascending=False).iloc[0]

# KPI CARDS
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Students", total_students)
col2.metric("Average Level", round(avg_level, 1))
col3.metric("Placement Rate", f"{placement_rate:.1f}%")
col4.metric("Interview Clearing Rate", f"{interview_rate:.1f}%")

st.markdown("---")

# INSIGHTS
if top_failure_skill is not None:
    st.info(f"Most students fail in **{top_failure_skill['skill']}** with **{top_failure_skill['failures']}** failed attempts.")
st.success(f"Best performing college by average level is **{best_college['college']}**.")

# CHART 1 — Level Distribution
st.subheader("Student Level Distribution")
fig1 = px.histogram(
    filtered_students,
    x="current_level",
    nbins=10,
    title="Learning Level Distribution",
    labels={"current_level": "Current Level", "count": "Students"}
)
st.plotly_chart(fig1, use_container_width=True)

# CHART 2 — College Comparison
st.subheader("Students by College")
college_counts = filtered_students["college"].value_counts().reset_index()
college_counts.columns = ["college", "count"]
fig2 = px.bar(
    college_counts,
    x="college",
    y="count",
    title="Students Per College",
    labels={"count": "Number of Students"}
)
fig2.update_layout(bargap=0.25, bargroupgap=0.15)
fig2.update_traces(marker_line_width=1, marker_line_color="black")
st.plotly_chart(fig2, use_container_width=True)

# CHART 3 — Skill Score Analysis
st.subheader("Skill Score Analysis")
fig3 = px.box(
    filtered_assessments,
    x="skill",
    y="score",
    color="skill",
    title="Skill Score Distribution",
    labels={"score": "Score"}
)
st.plotly_chart(fig3, use_container_width=True)

# CHART 4 — Pass Rate by Skill
st.subheader("Pass Rate by Skill")
pass_rate = filtered_assessments.groupby("skill")["passed"].mean().reset_index()
pass_rate["passed"] = pass_rate["passed"] * 100
fig4 = px.bar(
    pass_rate,
    x="skill",
    y="passed",
    title="Skill Pass Percentage",
    labels={"passed": "Pass Rate (%)"}
)
fig4.update_layout(bargap=0.25, bargroupgap=0.15)
fig4.update_traces(marker_line_width=1, marker_line_color="black")
st.plotly_chart(fig4, use_container_width=True)

# CHART 5 — Placement Funnel
st.subheader("Placement Funnel")
funnel_data = pd.DataFrame({
    "Stage": [
        "Signed Up",
        "Level 50+",
        "Interview Cleared",
        "Placed"
    ],
    "Count": [
        len(filtered_students),
        len(filtered_students[filtered_students["current_level"] >= 50]),
        len(filtered_placements[filtered_placements["interview_cleared"] == True]),
        len(filtered_placements[filtered_placements["placed"] == True])
    ]
})
fig5 = px.funnel(
    funnel_data,
    x="Count",
    y="Stage",
    title="Placement Funnel"
)
st.plotly_chart(fig5, use_container_width=True)

# CHART 6 — Signup Trend
st.subheader("Signup Trend")
if not filtered_students.empty:
    signup_trend = filtered_students.groupby("signup_date").size().reset_index(name="count")
    fig6 = px.line(
        signup_trend,
        x="signup_date",
        y="count",
        title="Signup Trend",
        labels={"count": "Signups", "signup_date": "Signup Date"}
    )
    st.plotly_chart(fig6, use_container_width=True)
else:
    st.write("No signup trend data for the selected filters.")

# CHART 7 — Package Distribution
st.subheader("Package Distribution")
fig7 = px.histogram(
    filtered_placements,
    x="package_lpa",
    title="Package Distribution",
    labels={"package_lpa": "Package (LPA)", "count": "Students"}
)
fig7.update_layout(bargap=0.25, bargroupgap=0.15)
fig7.update_traces(marker_line_width=1, marker_line_color="black")
st.plotly_chart(fig7, use_container_width=True)

# CHART 8 — Skill Heatmap
st.subheader("Skill Score Heatmap")
heatmap_data = filtered_assessments.pivot_table(
    values="score",
    index="skill",
    aggfunc="mean"
)
if not heatmap_data.empty:
    fig, ax = plt.subplots(figsize=(6, 3))
    sns.heatmap(
        heatmap_data,
        annot=True,
        fmt=".1f",
        cmap="Blues",
        cbar=True,
        ax=ax
    )
    ax.set_title("Average Score by Skill")
    st.pyplot(fig)
    plt.close(fig)
else:
    st.write("No heatmap data available for the selected filters.")

st.markdown("---")

# ANOMALY DETECTION
st.subheader("Anomaly Detection")
low_scores = filtered_assessments[filtered_assessments["score"] < 40]
if not low_scores.empty:
    st.warning(f"{len(low_scores)} assessment records scored below 40.")
else:
    st.success("No low-score anomalies detected.")

high_levels = filtered_students[filtered_students["current_level"] > 70]
if not high_levels.empty:
    st.success(f"{len(high_levels)} students have crossed level 70.")

# RAW DATA
st.subheader("Raw Data")
with st.expander("Student data"):
    st.dataframe(filtered_students.reset_index(drop=True))
with st.expander("Assessment data"):
    st.dataframe(filtered_assessments.reset_index(drop=True))
with st.expander("Placement data"):
    st.dataframe(filtered_placements.reset_index(drop=True))
