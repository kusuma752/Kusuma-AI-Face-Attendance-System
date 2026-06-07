import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Face Attendance Dashboard",
    layout="wide"
)

# ---------------- HEADER ----------------
st.markdown(
    """
    <h1 style='text-align:center; color:green;'>
    🎓 Face Attendance Dashboard
    </h1>
    """,
    unsafe_allow_html=True
)

try:

    # ---------------- LOAD CSV ----------------
    df = pd.read_csv("attendance.csv")

    st.success("✅ Attendance Loaded Successfully")

    # ---------------- SEARCH ----------------
    search = st.text_input("🔍 Search Student")

    # ---------------- DATE FILTER ----------------
    selected_date = st.selectbox(
        "📅 Select Date",
        ["All"] + list(df["Date"].unique())
    )

    # ---------------- FILTERS ----------------
    if search:
        df = df[
            df["Name"].str.contains(
                search,
                case=False
            )
        ]

    if selected_date != "All":
        df = df[
            df["Date"] == selected_date
        ]

    # ---------------- METRICS ----------------
    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "👥 Total Records",
            len(df)
        )

    with col2:

        if "Status" in df.columns:
            present_count = len(
                df[df["Status"] == "Present"]
            )
        else:
            present_count = len(df)

        st.metric(
            "✅ Present",
            present_count
        )

    # ---------------- TABLE ----------------
    st.subheader("📋 Attendance Records")

    st.dataframe(
        df,
        use_container_width=True
    )

    # ---------------- BAR CHART ----------------
    st.subheader("📊 Attendance Chart")

    if len(df) > 0:

        attendance_count = df["Name"].value_counts()

        st.bar_chart(attendance_count)

        # ---------------- PIE CHART ----------------
        st.subheader("🥧 Attendance Distribution")

        fig, ax = plt.subplots()

        ax.pie(
            attendance_count,
            labels=attendance_count.index,
            autopct="%1.1f%%"
        )

        ax.axis("equal")

        st.pyplot(fig)

    else:

        st.warning(
            "No attendance records found."
        )

    # ---------------- DOWNLOAD ----------------
    st.subheader("📥 Export Data")

    with open(
        "attendance.csv",
        "rb"
    ) as file:

        st.download_button(
            label="📥 Download Attendance CSV",
            data=file,
            file_name="attendance.csv",
            mime="text/csv"
        )

except Exception as e:

    st.error(
        "❌ attendance.csv file not found"
    )

    st.write(e)