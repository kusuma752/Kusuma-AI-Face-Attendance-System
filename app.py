import streamlit as st
import pandas as pd
import os
import subprocess
import matplotlib.pyplot as plt

from streamlit_webrtc import webrtc_streamer
# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Kusuma AI Face Attendance",
    page_icon="📸",
    layout="wide"
)
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:

    st.title("Login")

    username = st.text_input("Username")
    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login"):

        if username == "admin" and password == "admin123":

            st.session_state.logged_in = True
            st.rerun()

        else:
            st.error("Invalid Login")

    st.stop()

# ---------------- AUTO FILE SETUP ----------------
if not os.path.exists("attendance.csv"):
    df_init = pd.DataFrame(columns=["ID", "Name", "Time", "Date", "Status"])
    df_init.to_csv("attendance.csv", index=False)

if not os.path.exists("known_faces"):
    os.makedirs("known_faces")

# ---------------- HEADER ----------------
st.markdown("""
<h1 style='text-align:center;color:#00ff88;'>
📸 KUSUMA AI FACE ATTENDANCE SYSTEM
</h1>
<hr>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR MENU ----------------
# ---------------- SIDEBAR MENU ----------------

menu = st.sidebar.selectbox(
    "📋 Menu",
    ["Home", "Students", "Attendance Records", "Add Student"]
)

st.sidebar.success("Welcome Admin")

if st.sidebar.button("🚪 Logout"):
    st.session_state.logged_in = False
    st.rerun()
# ---------------- HOME ----------------
if menu == "Home":

    st.markdown("""
    ## 🏠 Welcome

    ### Features:
    - Face Recognition Attendance
    - Auto Marking
    - Dashboard Analytics
    - CSV Export
    """)

    st.subheader("📸 Live Camera")

    webrtc_streamer(
        key="camera",
        media_stream_constraints={
            "video": {
                "width": 640,
                "height": 480
            },
            "audio": False
        }
    )

# ---------------- STUDENTS ----------------
elif menu == "Students":

    st.header("👨‍🎓 Students List")

    images = os.listdir("known_faces")

    if len(images) == 0:
        st.warning("No Students Found")
    else:
        st.success(f"Total Students: {len(images)}")

        cols = st.columns(3)

        for i, img in enumerate(images):
            with cols[i % 3]:
                st.image(os.path.join("known_faces", img), width=200)
                st.write(img.split(".")[0])

# ---------------- ATTENDANCE ----------------
elif menu == "Attendance Records":

    st.header("📋 Attendance Data")

    df = pd.read_csv("attendance.csv")

    search = st.text_input("🔍 Search Student")

    if search:
        df = df[df["Name"].str.contains(search, case=False)]

    if "Date" in df.columns:
        date = st.selectbox("📅 Select Date", ["All"] + list(df["Date"].unique()))
        if date != "All":
            df = df[df["Date"] == date]

    st.metric("👥 Total Records", len(df))

    st.dataframe(df, use_container_width=True)

    if len(df) > 0:

        st.subheader("📊 Graph")

        count = df["Name"].value_counts()

        st.bar_chart(count)

        fig, ax = plt.subplots()
        ax.pie(count, labels=count.index, autopct="%1.1f%%")
        ax.axis("equal")

        st.pyplot(fig)

    with open("attendance.csv", "rb") as file:
        st.download_button("📥 Download CSV", file, "attendance.csv")

# ---------------- ADD STUDENT ----------------
elif menu == "Add Student":

    st.header("➕ Add Student")

    name = st.text_input("Enter Name")
    image = st.file_uploader("Upload Photo", type=["jpg", "png", "jpeg"])

    if st.button("Save"):

        if name and image:

            path = os.path.join("known_faces", f"{name}.jpg")

            with open(path, "wb") as f:
                f.write(image.getbuffer())

            st.success(f"{name} Added Successfully")

        else:
            st.warning("Enter name and upload image") 