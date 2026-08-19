import os
import glob
import time
import html as html_lib
from datetime import datetime

import pandas as pd
import streamlit as st


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="ADV Attendance",
    page_icon="🟢",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# CONFIG
# ============================================================

IMAGES_DIR = "images"
ATTENDANCE_DIR = "attendance"
OLD_ATTENDANCE_FILE = "attendance.csv"


# ============================================================
# CSS
# ============================================================

st.html(
    """
    <style>

    /* ======================================================
       MAIN APP
       ====================================================== */

    .stApp {
        background:
            radial-gradient(
                circle at 10% 10%,
                rgba(0, 255, 90, 0.055),
                transparent 25%
            ),
            radial-gradient(
                circle at 90% 90%,
                rgba(0, 255, 90, 0.035),
                transparent 30%
            ),
            #050805;

        color: #e8f5eb;
    }

    .block-container {
        max-width: 1500px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }


    /* ======================================================
       SIDEBAR
       ====================================================== */

    section[data-testid="stSidebar"] {
        background:
            linear-gradient(
                180deg,
                #071008 0%,
                #030603 100%
            );

        border-right: 1px solid rgba(0,255,100,0.14);
    }

    section[data-testid="stSidebar"] > div {
        padding-top: 1.5rem;
    }

    .sidebar-logo {
        text-align: center;
        padding: 10px 0 25px 0;
    }

    .sidebar-icon {
        width: 58px;
        height: 58px;

        margin: 0 auto 12px auto;

        display: flex;
        align-items: center;
        justify-content: center;

        border-radius: 17px;

        background:
            linear-gradient(
                135deg,
                #00ff66,
                #00b84a
            );

        color: #031006;

        font-size: 28px;
        font-weight: 900;

        box-shadow:
            0 0 30px rgba(0,255,100,0.25);
    }

    .sidebar-title {
        color: #ffffff;
        font-size: 21px;
        font-weight: 800;
        letter-spacing: 1px;
    }

    .sidebar-subtitle {
        color: #66806d;
        font-size: 11px;
        margin-top: 5px;
    }

    .sidebar-status {
        color: #00ff66;
        font-size: 13px;
        font-weight: 700;
    }

    .sidebar-info {
        color: #718676;
        font-size: 12px;
        line-height: 1.7;
    }


    /* ======================================================
       HEADER
       ====================================================== */

    .header {
        display: flex;
        justify-content: space-between;
        align-items: center;

        padding: 28px 30px;

        margin-bottom: 25px;

        border-radius: 20px;

        background:
            linear-gradient(
                145deg,
                rgba(10,25,12,0.96),
                rgba(4,10,5,0.96)
            );

        border: 1px solid rgba(0,255,100,0.13);

        box-shadow:
            0 15px 45px rgba(0,0,0,0.30);
    }

    .header-title {
        color: #ffffff;

        font-size: 32px;
        font-weight: 850;

        letter-spacing: -0.5px;
    }

    .header-title span {
        color: #00ff66;

        text-shadow:
            0 0 18px rgba(0,255,100,0.25);
    }

    .header-subtitle {
        color: #718676;

        font-size: 13px;

        margin-top: 7px;
    }

    .live-badge {
        display: flex;
        align-items: center;
        gap: 9px;

        padding: 9px 15px;

        border-radius: 50px;

        background:
            rgba(0,255,100,0.07);

        border:
            1px solid rgba(0,255,100,0.20);

        color: #00ff66;

        font-size: 12px;
        font-weight: 750;

        letter-spacing: 0.5px;
    }

    .live-dot {
        width: 8px;
        height: 8px;

        border-radius: 50%;

        background: #00ff66;

        box-shadow:
            0 0 12px #00ff66;
    }


    /* ======================================================
       METRIC CARDS
       ====================================================== */

    .metric {
        position: relative;

        min-height: 145px;

        padding: 23px;

        border-radius: 18px;

        background:
            linear-gradient(
                145deg,
                rgba(10,24,12,0.96),
                rgba(5,12,6,0.96)
            );

        border:
            1px solid rgba(0,255,100,0.11);

        box-shadow:
            0 10px 30px rgba(0,0,0,0.25);

        overflow: hidden;
    }

    .metric::after {
        content: "";

        position: absolute;

        width: 110px;
        height: 110px;

        right: -45px;
        top: -45px;

        border-radius: 50%;

        background:
            rgba(0,255,100,0.035);
    }

    .metric-icon {
        font-size: 22px;
        margin-bottom: 11px;
    }

    .metric-label {
        color: #718676;

        font-size: 11px;

        text-transform: uppercase;

        letter-spacing: 1px;

        font-weight: 700;
    }

    .metric-value {
        color: #ffffff;

        font-size: 31px;

        font-weight: 850;

        margin-top: 4px;
    }

    .green {
        color: #00ff66;

        text-shadow:
            0 0 16px rgba(0,255,100,0.15);
    }


    /* ======================================================
       SECTION TITLE
       ====================================================== */

    .section-title {
        color: #ffffff;

        font-size: 18px;

        font-weight: 800;

        margin-top: 27px;
        margin-bottom: 14px;
    }


    /* ======================================================
       SESSION CARDS
       ====================================================== */

    .session {
        padding: 20px 22px;

        min-height: 82px;

        border-radius: 16px;

        background:
            rgba(8,17,9,0.90);

        border:
            1px solid rgba(0,255,100,0.10);
    }

    .session-label {
        color: #617966;

        font-size: 10px;

        text-transform: uppercase;

        letter-spacing: 1px;

        font-weight: 700;
    }

    .session-value {
        color: #eaffef;

        font-size: 14px;

        font-weight: 650;

        margin-top: 6px;

        word-break: break-word;
    }


    /* ======================================================
       PROGRESS
       ====================================================== */

    .progress-wrapper {
        margin-top: 23px;
        margin-bottom: 25px;
    }

    .progress-header {
        display: flex;

        justify-content: space-between;

        color: #718676;

        font-size: 12px;

        margin-bottom: 8px;
    }

    .progress-bg {
        width: 100%;

        height: 8px;

        background: #142017;

        border-radius: 20px;

        overflow: hidden;
    }

    .progress-fill {
        height: 100%;

        border-radius: 20px;

        background:
            linear-gradient(
                90deg,
                #00a944,
                #00ff66
            );

        box-shadow:
            0 0 15px rgba(0,255,100,0.30);
    }


    /* ======================================================
       EMPTY STATE
       ====================================================== */

    .empty {
        text-align: center;

        padding: 55px 20px;

        border-radius: 18px;

        background:
            rgba(7,14,8,0.80);

        border:
            1px dashed rgba(0,255,100,0.15);
    }

    .empty-icon {
        font-size: 42px;
        margin-bottom: 12px;
    }

    .empty-title {
        color: #ffffff;

        font-size: 18px;

        font-weight: 750;
    }

    .empty-text {
        color: #657a6b;

        font-size: 13px;

        margin-top: 7px;
    }


    /* ======================================================
       ACTIVITY
       ====================================================== */

    .activity {
        padding: 18px;

        min-height: 125px;

        border-radius: 16px;

        background:
            rgba(8,17,9,0.90);

        border:
            1px solid rgba(0,255,100,0.10);
    }

    .activity-dot {
        color: #00ff66;

        font-size: 22px;

        text-shadow:
            0 0 12px rgba(0,255,100,0.5);
    }

    .activity-name {
        color: #ffffff;

        font-size: 14px;

        font-weight: 750;

        margin-top: 8px;
    }

    .activity-time {
        color: #617966;

        font-size: 10px;

        margin-top: 5px;
    }


    /* ======================================================
       FOOTER
       ====================================================== */

    .footer {
        text-align: center;

        color: #3e5143;

        font-size: 11px;

        margin-top: 45px;

        padding-top: 20px;

        border-top:
            1px solid rgba(0,255,100,0.06);
    }


    /* ======================================================
       STREAMLIT DATAFRAME
       ====================================================== */

    [data-testid="stDataFrame"] {
        border-radius: 14px;
        overflow: hidden;
    }


    /* ======================================================
       BUTTON
       ====================================================== */

    .stButton > button {
        border-radius: 10px;

        border:
            1px solid rgba(0,255,100,0.20);

        background:
            rgba(0,255,100,0.06);

        color: #00ff66;

        font-weight: 700;
    }

    .stButton > button:hover {
        border-color: #00ff66;

        background:
            rgba(0,255,100,0.12);

        color: #ffffff;

        box-shadow:
            0 0 18px rgba(0,255,100,0.12);
    }

    </style>
    """
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def find_attendance_files():
    """
    Find all session-based attendance CSV files.
    Supports:

        attendance/attendance_*.csv

    and the older:

        attendance.csv
    """

    files = []

    if os.path.isdir(ATTENDANCE_DIR):

        files.extend(
            glob.glob(
                os.path.join(
                    ATTENDANCE_DIR,
                    "attendance_*.csv"
                )
            )
        )

    if os.path.exists(OLD_ATTENDANCE_FILE):
        files.append(OLD_ATTENDANCE_FILE)

    return sorted(
        list(set(files)),
        key=os.path.getmtime,
        reverse=True
    )


def latest_attendance_file():
    files = find_attendance_files()

    if not files:
        return None

    return files[0]


def count_known_faces():
    if not os.path.isdir(IMAGES_DIR):
        return 0

    return len(
        [
            file
            for file in os.listdir(IMAGES_DIR)
            if file.lower().endswith(
                (
                    ".jpg",
                    ".jpeg",
                    ".png",
                    ".bmp",
                )
            )
        ]
    )


def load_csv(path):
    if not path:
        return None

    try:
        return pd.read_csv(path)

    except Exception as error:
        st.error(
            f"Could not read {path}: {error}"
        )

        return None


def safe_text(value):
    return html_lib.escape(
        str(value)
    )


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.html(
        """
        <div class="sidebar-logo">

            <div class="sidebar-icon">
                ◉
            </div>

            <div class="sidebar-title">
                ADV ATTENDANCE
            </div>

            <div class="sidebar-subtitle">
                FACE RECOGNITION SYSTEM
            </div>

        </div>
        """
    )

    st.divider()

    st.markdown(
        "### 🟢 System"
    )

    st.html(
        """
        <div class="sidebar-status">
            ● SYSTEM ONLINE
        </div>

        <div class="sidebar-info">
            Attendance monitoring is active.
        </div>
        """
    )

    st.divider()

    st.markdown(
        "### ⚙️ Controls"
    )

    auto_refresh = st.checkbox(
        "Live updates",
        value=True
    )

    refresh_seconds = st.slider(
        "Refresh interval",
        min_value=2,
        max_value=10,
        value=3
    )

    if st.button(
        "🔄 Refresh Now",
        use_container_width=True
    ):
        st.rerun()

    st.divider()

    st.html(
        """
        <div class="sidebar-info">
            <b>ADV Attendance</b><br>
            Intelligent attendance monitoring<br><br>
            • Face recognition<br>
            • Session tracking<br>
            • Real-time dashboard<br>
            • Attendance analytics
        </div>
        """
    )


# ============================================================
# GET CURRENT SESSION
# ============================================================

latest_file = latest_attendance_file()

df = load_csv(
    latest_file
)


# ============================================================
# CALCULATE METRICS
# ============================================================

total_known = count_known_faces()

if (
    df is not None
    and not df.empty
    and "name" in df.columns
):

    present_count = df[
        "name"
    ].nunique()

else:

    present_count = 0


if total_known > 0:

    attendance_percentage = (
        present_count /
        total_known
    ) * 100

else:

    attendance_percentage = 0


attendance_percentage = min(
    attendance_percentage,
    100
)


# ============================================================
# HEADER
# ============================================================

st.html(
    """
    <div class="header">

        <div>

            <div class="header-title">
                Attendance <span>Dashboard</span>
            </div>

            <div class="header-subtitle">
                Real-time face recognition attendance monitoring
            </div>

        </div>

        <div class="live-badge">

            <div class="live-dot"></div>

            LIVE MONITORING

        </div>

    </div>
    """
)


# ============================================================
# METRIC CARDS
# ============================================================

col1, col2, col3, col4 = st.columns(4)


with col1:

    st.html(
        f"""
        <div class="metric">

            <div class="metric-icon">
                🟢
            </div>

            <div class="metric-label">
                Present Today
            </div>

            <div class="metric-value green">
                {present_count}
            </div>

        </div>
        """
    )


with col2:

    st.html(
        f"""
        <div class="metric">

            <div class="metric-icon">
                👥
            </div>

            <div class="metric-label">
                Known Faces
            </div>

            <div class="metric-value">
                {total_known}
            </div>

        </div>
        """
    )


with col3:

    st.html(
        f"""
        <div class="metric">

            <div class="metric-icon">
                📊
            </div>

            <div class="metric-label">
                Attendance Rate
            </div>

            <div class="metric-value green">
                {attendance_percentage:.0f}%
            </div>

        </div>
        """
    )


with col4:

    total_sessions = len(
        find_attendance_files()
    )

    st.html(
        f"""
        <div class="metric">

            <div class="metric-icon">
                📁
            </div>

            <div class="metric-label">
                Sessions
            </div>

            <div class="metric-value">
                {total_sessions}
            </div>

        </div>
        """
    )


# ============================================================
# PROGRESS
# ============================================================

if total_known > 0:

    st.html(
        f"""
        <div class="progress-wrapper">

            <div class="progress-header">

                <span>
                    SESSION ATTENDANCE
                </span>

                <span>
                    {present_count} / {total_known}
                </span>

            </div>

            <div class="progress-bg">

                <div
                    class="progress-fill"
                    style="width:{attendance_percentage}%"
                ></div>

            </div>

        </div>
        """
    )


# ============================================================
# CURRENT SESSION
# ============================================================

st.html(
    """
    <div class="section-title">
        📡 Current Session
    </div>
    """
)

session_col1, session_col2 = st.columns(
    [2, 1]
)


with session_col1:

    if latest_file:

        filename = safe_text(
            os.path.basename(
                latest_file
            )
        )

    else:

        filename = "No attendance session"


    st.html(
        f"""
        <div class="session">

            <div class="session-label">
                ACTIVE ATTENDANCE FILE
            </div>

            <div class="session-value">
                {filename}
            </div>

        </div>
        """
    )


with session_col2:

    if latest_file:

        modified = datetime.fromtimestamp(
            os.path.getmtime(
                latest_file
            )
        )

        date_text = modified.strftime(
            "%d %b %Y • %I:%M:%S %p"
        )

    else:

        date_text = "—"


    st.html(
        f"""
        <div class="session">

            <div class="session-label">
                SESSION FILE TIME
            </div>

            <div class="session-value">
                {safe_text(date_text)}
            </div>

        </div>
        """
    )


# ============================================================
# LIVE ATTENDANCE
# ============================================================

st.html(
    """
    <div class="section-title">
        🟢 Live Attendance
    </div>
    """
)


if df is None or df.empty:

    st.html(
        """
        <div class="empty">

            <div class="empty-icon">
                📷
            </div>

            <div class="empty-title">
                Waiting for attendance
            </div>

            <div class="empty-text">
                Start the face recognition camera
                to begin recording attendance.
            </div>

        </div>
        """
    )

else:

    display_df = df.copy()

    if "timestamp" in display_df.columns:

        display_df = display_df.sort_values(
            "timestamp",
            ascending=False
        )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# RECENT ACTIVITY
# ============================================================

if (
    df is not None
    and not df.empty
    and "name" in df.columns
):

    st.html(
        """
        <div class="section-title">
            ⚡ Recent Activity
        </div>
        """
    )

    recent = df.tail(
        min(5, len(df))
    ).iloc[::-1]

    activity_columns = st.columns(
        len(recent)
    )

    for column, (_, row) in zip(
        activity_columns,
        recent.iterrows()
    ):

        name = safe_text(
            row.get(
                "name",
                "Unknown"
            )
        )

        timestamp = safe_text(
            row.get(
                "timestamp",
                "—"
            )
        )

        with column:

            st.html(
                f"""
                <div class="activity">

                    <div class="activity-dot">
                        ●
                    </div>

                    <div class="activity-name">
                        {name}
                    </div>

                    <div class="activity-time">
                        {timestamp}
                    </div>

                </div>
                """
            )


# ============================================================
# SESSION HISTORY
# ============================================================

st.html(
    """
    <div class="section-title">
        📁 Attendance History
    </div>
    """
)


all_files = find_attendance_files()


if all_files:

    history = []

    for file in all_files:

        history_df = load_csv(
            file
        )

        if (
            history_df is not None
            and not history_df.empty
            and "name" in history_df.columns
        ):

            count = history_df[
                "name"
            ].nunique()

        else:

            count = 0


        modified = datetime.fromtimestamp(
            os.path.getmtime(file)
        )


        history.append(
            {
                "Session":
                    os.path.basename(file),

                "Date":
                    modified.strftime(
                        "%d %b %Y"
                    ),

                "Started":
                    modified.strftime(
                        "%I:%M:%S %p"
                    ),

                "Present":
                    count
            }
        )


    history_df = pd.DataFrame(
        history
    )

    st.dataframe(
        history_df,
        use_container_width=True,
        hide_index=True
    )

else:

    st.html(
        """
        <div class="empty">

            <div class="empty-icon">
                📂
            </div>

            <div class="empty-title">
                No sessions found
            </div>

            <div class="empty-text">
                Attendance sessions will appear here
                after the camera starts recording.
            </div>

        </div>
        """
    )


# ============================================================
# FOOTER
# ============================================================

st.html(
    """
    <div class="footer">

        ADV ATTENDANCE •
        INTELLIGENT FACE RECOGNITION SYSTEM

        <br><br>

        Secure • Real-time • Session-based

    </div>
    """
)


# ============================================================
# AUTO REFRESH
# ============================================================

if auto_refresh:

    time.sleep(
        refresh_seconds
    )

    st.rerun()