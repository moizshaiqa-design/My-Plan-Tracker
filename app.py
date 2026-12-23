
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from datetime import date, timedelta
from collections import defaultdict

import database as db


# --------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="My Life Tracker",
    page_icon="🌸",
    layout="wide"
)

db.initialize_database()




# --------------------------------
# YOUR EXISTING DASHBOARD STARTS HERE
# --------------------------------


# --------------------------------
# 2. LOAD CSS
# --------------------------------

def load_css():
    with open("style.css", "r", encoding="utf-8") as file:
        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )

load_css()

# --------------------------------
# 3. LOAD DATA
# --------------------------------

today = date.today()

all_tasks = db.get_all_tasks()

df = pd.DataFrame(all_tasks)

if not df.empty:
    df["task_date"] = pd.to_datetime(
        df["task_date"]
    ).dt.date

# --------------------------------
# 4. HELPER FUNCTIONS
# --------------------------------

def daily_stats(tasks):

    total = len(tasks)

    completed = sum(
        task["completed"] for task in tasks
    )

    percentage = (
        completed / total * 100
        if total else 0
    )

    return total, completed, percentage

def get_day_status(day):

    tasks = [
        task for task in all_tasks
        if task["task_date"] == day.isoformat()
    ]

    if not tasks:
        return None

    return all(
        task["completed"] == 1
        for task in tasks
    )

def calculate_streak():

    # Today's unfinished tasks should not
    # break the streak before midnight.

    today_tasks = [
        task for task in all_tasks
        if task["task_date"] == today.isoformat()
    ]

    if today_tasks and all(
        task["completed"] == 1
        for task in today_tasks
    ):
        current_day = today
    else:
        current_day = today - timedelta(days=1)

    streak = 0

    while True:

        status = get_day_status(current_day)

        if status is not True:
            break

        streak += 1
        current_day -= timedelta(days=1)

    return streak

def calculate_best_streak():

    if not all_tasks:
        return 0

    first_day = date.fromisoformat(
        min(task["task_date"] for task in all_tasks)
    )

    best = 0
    current = 0

    day = first_day

    while day <= today:

        status = get_day_status(day)

        if status is True:
            current += 1
            best = max(best, current)
        else:
            current = 0

        day += timedelta(days=1)

    return best

def get_completion_rate(tasks):

    if not tasks:
        return 0

    completed = sum(
        task["completed"] for task in tasks
    )

    return completed / len(tasks) * 100

# --------------------------------
# 5. SIDEBAR NAVIGATION
# --------------------------------

with st.sidebar:

    st.markdown("# 🌸 Life Tracker")

    st.caption("Your little space to grow.")

    page = st.radio(
        "NAVIGATION",
        [
            "🏠 Dashboard",
            "📝 My Tasks",
            "📅 Calendar",
            "📊 Reports"
        ],
        key="main_navigation"
    )

    st.divider()

    st.markdown("### ✨ Daily reminder")

    st.write(
        "Small progress is still progress. "
        "Keep showing up for yourself!"
    )

# --------------------------------
# 6. DASHBOARD
# --------------------------------

if page == "🏠 Dashboard":

    st.title("Good day! 🌷")

    st.write(
        "Welcome to your personal productivity space."
    )

    st.caption(today.strftime("%A, %d %B %Y"))

    today_tasks = db.get_tasks(today)

    total, completed, percentage = daily_stats(
        today_tasks
    )

    streak = calculate_streak()
    best_streak = calculate_best_streak()

    # Metrics

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "🔥 Current Streak",
        f"{streak} days"
    )

    col2.metric(
        "🏆 Best Streak",
        f"{best_streak} days"
    )

    col3.metric(
        "✅ Tasks Completed",
        f"{completed}/{total}"
    )

    col4.metric(
        "🌸 Today's Progress",
        f"{percentage:.0f}%"
    )

    st.divider()

    # Progress bar

    st.subheader("Your daily progress")

    st.progress(
        percentage / 100,
        text=f"{percentage:.0f}% completed"
    )

    if total > 0 and completed == total:

        st.balloons()

        st.markdown(
            """
            <div class="celebration">
                🎉 YOU DID IT! 🎉
                <br>
                All tasks completed!
                <br>
                Proud of you! 💗
            </div>
            """,
            unsafe_allow_html=True
        )

    elif total == 0:

        st.info(
            "You haven't added any tasks today. "
            "Start planning your day! 🌸"
        )

    else:

        st.write(
            f"Only {total - completed} tasks left. "
            "You've got this! 💪"
        )

    st.divider()

    # Today's tasks

    st.subheader("Today's checklist")

    if today_tasks:

        for task in today_tasks:

            st.write(
                ("✅ " if task["completed"] else "⬜ ")
                + task["task"]
            )

    else:

        st.write("Your checklist is waiting for you.")

    st.divider()

    # Quick calendar summary

    st.subheader("Your consistency journey")

    st.write(
        "Visit the Calendar section to see "
        "your GitHub-style activity heatmap."
    )

# --------------------------------
# 7. TASK MANAGEMENT
# --------------------------------

elif page == "📝 My Tasks":

    st.title("My Daily Tasks 📝")

    st.write(
        "Plan your day. Complete your tasks. "
        "Build consistency."
    )

    selected_date = st.date_input(
        "Choose a date",
        value=today,
        key="task_selected_date"
    )

    st.divider()

    # Add task form

    st.subheader("➕ Add a new task")

    with st.form("add_task_form",clear_on_submit=True):

        task_name = st.text_input(
            "What do you want to accomplish?",
            placeholder="Example: Write your task here"
        )

        category = st.selectbox(
            "Select category",
            [
                "Study",
                "Career",
                "Health",
                "Personal",
                "Fitness",
                "Other"
            ]
        )

        submitted = st.form_submit_button(
            "Add Task 🌸",
            use_container_width=True
        )

        if submitted:

            if task_name.strip():

                db.add_task(
                    task_name.strip(),
                    selected_date,
                    category
                )

                st.success("Task added successfully!")

                st.rerun()

            else:

                st.warning("Please enter a task name.")

    st.divider()

    # Display tasks

    st.subheader(
        f"Your tasks for {selected_date.strftime('%d %B %Y')}"
    )

    tasks = db.get_tasks(selected_date)

    total, completed, percentage = daily_stats(tasks)

    st.progress(
        percentage / 100,
        text=f"{completed}/{total} tasks completed"
    )

    if tasks:

        for task in tasks:

            col1, col2 = st.columns([5, 1])

            with col1:

                task_key = f"task_{task['id']}"

                st.checkbox(
                    f"{task['task']} · {task['category']}",
                    value=bool(task["completed"]),
                    key=task_key,
                    on_change=lambda task_id=task["id"],
                    key_name=task_key: db.update_task(
                        task_id,
                        st.session_state[key_name]
                    )
                )

            with col2:

                if st.button(
                    "🗑️",
                    key=f"delete_{task['id']}"
                ):

                    db.delete_task(task["id"])

                    st.rerun()

        # Celebration only once per date

        if total > 0 and completed == total:

            celebration_key = f"celebrated_{selected_date}"

            if not st.session_state.get(
                celebration_key,
                False
            ):

                st.balloons()

                st.session_state[celebration_key] = True

                st.success(
                    "Amazing! Every task is complete! 🎉"
                )

    else:

        st.info(
            "No tasks yet. Add your first task above!"
        )

# --------------------------------
# 8. GITHUB STYLE ACTIVITY CALENDAR
# --------------------------------

elif page == "📅 Calendar":

    st.title("My Consistency Calendar 🌸")

    st.write(
        "Every little square represents a day "
        "in your journey."
    )

    st.caption(
        "Darker pink = more complete tasks. "
        "Empty squares = no recorded tasks."
    )

    # Last 365 days

    start_date = today - timedelta(days=364)

    # Align calendar to Monday

    calendar_start = start_date - timedelta(
        days=start_date.weekday()
    )

    calendar_end = today

    weeks = (
        (calendar_end - calendar_start).days // 7
    ) + 1

    z = [[None for _ in range(weeks)] for _ in range(7)]

    customdata = [
        [[None, None] for _ in range(weeks)]
        for _ in range(7)
    ]

    for week in range(weeks):

        for weekday in range(7):

            day = calendar_start + timedelta(
                days=week * 7 + weekday
            )

            if day < start_date or day > today:
                continue

            day_tasks = [
                task for task in all_tasks
                if task["task_date"] == day.isoformat()
            ]

            if day_tasks:

                total = len(day_tasks)

                completed = sum(
                    task["completed"] for task in day_tasks
                )

                ratio = completed / total

                z[weekday][week] = ratio

                customdata[weekday][week] = [
                    completed,
                    total
                ]

    x_values = [
        (
            calendar_start + timedelta(weeks=i)
        ).isoformat()
        for i in range(weeks)
    ]

    tick_values = []
    tick_labels = []

    for i in range(weeks):

        week_start = calendar_start + timedelta(
            weeks=i
        )

        if week_start.day <= 7:

            tick_values.append(week_start.isoformat())

            tick_labels.append(
                week_start.strftime("%b")
            )

    fig = go.Figure(
        data=go.Heatmap(
            z=z,
            x=x_values,
            y=[
                "Mon", "Tue", "Wed",
                "Thu", "Fri", "Sat", "Sun"
            ],
            customdata=customdata,
            colorscale=[
                [0.0, "#FCE7F3"],
                [0.25, "#F9C5DE"],
                [0.5, "#F29AC4"],
                [0.75, "#E879A9"],
                [1.0, "#BE185D"]
            ],
            zmin=0,
            zmax=1,
            xgap=3,
            ygap=3,
            showscale=False,
            hovertemplate=(
                "%{x}<br>"
                "Completed: %{customdata[0]}"
                "/%{customdata[1]}"
                "<extra></extra>"
            )
        )
    )

    fig.update_layout(
        height=240,
        margin=dict(l=10, r=10, t=25, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            tickmode="array",
            tickvals=tick_values,
            ticktext=tick_labels,
            side="top",
            showgrid=False,
            zeroline=False
        ),
        yaxis=dict(
            autorange="reversed",
            showgrid=False,
            zeroline=False
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.divider()

    # Calendar summary

    st.subheader("Your calendar summary")

    col1, col2, col3 = st.columns(3)

    tracked_days = sum(
        1 for day in z
        for value in day
        if value is not None
    )

    perfect_days = sum(
        1 for day in z
        for value in day
        if value == 1
    )

    col1.metric(
        "Tracked Days",
        tracked_days
    )

    col2.metric(
        "Perfect Days",
        perfect_days
    )

    col3.metric(
        "Current Streak",
        f"{calculate_streak()} 🔥"
    )

# --------------------------------
# 9. ANALYTICS AND REPORTS
# --------------------------------

elif page == "📊 Reports":

    st.title("Your Performance Reports 📊")

    st.write(
        "Understand your habits and see how "
        "far you have come."
    )

    if df.empty:

        st.info(
            "No data available yet. "
            "Start adding and completing tasks!"
        )

    else:

        df["task_date"] = pd.to_datetime(
            df["task_date"]
        )

        # Overall statistics

        total_tasks = len(df)

        completed_tasks = int(
            df["completed"].sum()
        )

        overall_rate = (
            completed_tasks / total_tasks * 100
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Tasks",
            total_tasks
        )

        col2.metric(
            "Completed",
            completed_tasks
        )

        col3.metric(
            "Success Rate",
            f"{overall_rate:.1f}%"
        )

        st.divider()

        # Weekly report

        st.subheader("📅 Weekly Performance")

        week_start = pd.Timestamp(
            today - timedelta(days=today.weekday())
        )

        week_end = week_start + pd.Timedelta(days=6)

        weekly = df[
            (df["task_date"] >= week_start)
            & (df["task_date"] <= week_end)
        ]

        weekly_rate = get_completion_rate(
            weekly.to_dict("records")
        )

        st.metric(
            "Weekly Completion Rate",
            f"{weekly_rate:.1f}%"
        )

        st.progress(weekly_rate / 100)

        st.divider()

        # Monthly report

        st.subheader("🌷 Monthly Performance")

        monthly = df[
            (df["task_date"].dt.month == today.month)
            & (df["task_date"].dt.year == today.year)
        ]

        monthly_rate = get_completion_rate(
            monthly.to_dict("records")
        )

        st.metric(
            "Monthly Completion Rate",
            f"{monthly_rate:.1f}%"
        )

        st.progress(monthly_rate / 100)

        st.divider()

        # Daily performance chart

        st.subheader("📈 Daily Productivity")

        daily = (
            df.groupby("task_date")
            .agg(
                Total=("id", "count"),
                Completed=("completed", "sum")
            )
            .reset_index()
        )

        daily["Completion Rate"] = (
            daily["Completed"] / daily["Total"] * 100
        )

        chart = go.Figure()

        chart.add_trace(
            go.Scatter(
                x=daily["task_date"],
                y=daily["Completion Rate"],
                mode="lines+markers",
                fill="tozeroy",
                name="Completion Rate",
                line=dict(
                    color="#E879A9",
                    width=3
                )
            )
        )

        chart.update_layout(
            yaxis=dict(
                range=[0, 105],
                title="Completion (%)"
            ),
            xaxis_title="Date",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=350
        )

        st.plotly_chart(
            chart,
            use_container_width=True
        )

        st.divider()

        # Category performance

        st.subheader("📚 Category Performance")

        category_data = (
            df.groupby("category")
            .agg(
                Total=("id", "count"),
                Completed=("completed", "sum")
            )
            .reset_index()
        )

        category_data["Success Rate"] = (
            category_data["Completed"]
            / category_data["Total"] * 100
        )

        st.dataframe(
            category_data,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # Export report

        st.subheader("📥 Download Your Report")

        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download CSV Report",
            data=csv,
            file_name="my_life_tracker_report.csv",
            mime="text/csv"
        )

# --------------------------------
# 10. FOOTER
# --------------------------------

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#B66A91;">
        Made with 💗 | My Life Tracker
        <br>
        Becoming better, one day at a time. 🌷
    </div>
    """,
    unsafe_allow_html=True
)