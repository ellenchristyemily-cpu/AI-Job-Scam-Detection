
import streamlit as st
import os
import sys
import hmac
import pandas as pd

# Import modules folder
sys.path.append(
    os.path.join(os.path.dirname(__file__), "modules")
)

from auth import create_users_table, register_user, login_user
from scam_detector import detect_scam
from ml_detector import predict_job
from history import (
    create_history_table,
    save_history,
    get_history,
    get_all_history
)

# -------------------------------------
# PAGE SETTINGS
# -------------------------------------

st.set_page_config(
    page_title="AI Job Scam Detection",
    page_icon="🔍",
    layout="wide"
)

# -------------------------------------
# DATABASE INITIALIZATION
# -------------------------------------

os.makedirs("database", exist_ok=True)

create_users_table()
create_history_table()

# -------------------------------------
# SESSION STATE
# -------------------------------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

# -------------------------------------
# MAIN TITLE
# -------------------------------------

st.title("🔍 AI-Based Job Scam Detection System")

st.caption(
    "AI-powered screening of job advertisements"
)

# =====================================
# ADMIN DASHBOARD FUNCTION
# =====================================

def show_admin_dashboard():

    st.title("📊 Admin Dashboard")

    st.write(
        "Overall Job Scam Detection System Statistics"
    )

    # Get all prediction records
    records = get_all_history()

    if not records:
        st.info(
            "No job analysis records available yet."
        )
        return

    # ---------------------------------
    # Calculate Statistics
    # ---------------------------------

    total_jobs = len(records)

    fake_jobs = sum(
        1 for record in records
        if record[3] == "Potentially Fake Job"
    )

    genuine_jobs = sum(
        1 for record in records
        if record[3] == "Likely Genuine Job"
    )

    high_risk = sum(
        1 for record in records
        if record[6] == "High Risk"
    )

    medium_risk = sum(
        1 for record in records
        if record[6] == "Medium Risk"
    )

    low_risk = sum(
        1 for record in records
        if record[6] == "Low Risk"
    )

    # ---------------------------------
    # Main Metrics
    # ---------------------------------

    st.subheader("📌 Overall Statistics")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Analyses",
        total_jobs
    )

    col2.metric(
        "Genuine Jobs",
        genuine_jobs
    )

    col3.metric(
        "Fake Jobs",
        fake_jobs
    )

    st.divider()

    # ---------------------------------
    # Risk Level Metrics
    # ---------------------------------

    st.subheader("⚠️ Risk Level Statistics")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "High Risk",
        high_risk
    )

    col2.metric(
        "Medium Risk",
        medium_risk
    )

    col3.metric(
        "Low Risk",
        low_risk
    )

    st.divider()

    # ---------------------------------
    # Genuine vs Fake Chart
    # ---------------------------------

    st.subheader("📊 Genuine vs Fake Job Analysis")

    prediction_data = pd.DataFrame({
        "Prediction": [
            "Genuine Jobs",
            "Fake Jobs"
        ],
        "Count": [
            genuine_jobs,
            fake_jobs
        ]
    })

    st.bar_chart(
        prediction_data.set_index("Prediction")
    )

    st.divider()

    # ---------------------------------
    # Risk Level Chart
    # ---------------------------------

    st.subheader("📈 Risk Level Distribution")

    risk_data = pd.DataFrame({
        "Risk Level": [
            "High Risk",
            "Medium Risk",
            "Low Risk"
        ],
        "Count": [
            high_risk,
            medium_risk,
            low_risk
        ]
    })

    st.bar_chart(
        risk_data.set_index("Risk Level")
    )

    st.caption(
        "Dashboard statistics are based on saved prediction records. "
        "Automated predictions are screening results, not proof of fraud."
    )


# =====================================
# LOGIN / REGISTRATION / ADMIN LOGIN
# =====================================

if (
    not st.session_state.logged_in
    and not st.session_state.admin_logged_in
):

    page = st.radio(
        "Choose an option",
        [
            "Login",
            "Register",
            "Admin Login"
        ],
        horizontal=True
    )

    # ---------------------------------
    # USER REGISTRATION
    # ---------------------------------

    if page == "Register":

        st.subheader("Create New Account")

        username = st.text_input("Username")

        email = st.text_input("Email")

        password = st.text_input(
            "Password",
            type="password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password"
        )

        if st.button(
            "Register",
            use_container_width=True
        ):

            if not username or not email or not password:

                st.warning(
                    "Please fill all required fields."
                )

            elif "@" not in email or "." not in email:

                st.warning(
                    "Please enter a valid email address."
                )

            elif len(password) < 8:

                st.warning(
                    "Password must contain at least 8 characters."
                )

            elif password != confirm_password:

                st.error(
                    "Passwords do not match."
                )

            else:

                success = register_user(
                    username,
                    email,
                    password
                )

                if success:

                    st.success(
                        "Registration successful! Please login."
                    )

                else:

                    st.error(
                        "Username or email already exists."
                    )

    # ---------------------------------
    # USER LOGIN
    # ---------------------------------

    elif page == "Login":

        st.subheader("User Login")

        email = st.text_input(
            "Email Address"
        )

        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button(
            "Login",
            use_container_width=True
        ):

            if login_user(email, password):

                st.session_state.logged_in = True

                st.session_state.username = email

                st.rerun()

            else:

                st.error(
                    "Invalid email or password."
                )

    # ---------------------------------
    # ADMIN LOGIN
    # ---------------------------------

    elif page == "Admin Login":

        st.subheader("🔐 Administrator Login")

        admin_email = st.text_input(
            "Admin Email"
        )

        admin_password = st.text_input(
            "Admin Password",
            type="password"
        )

        if st.button(
            "Admin Login",
            use_container_width=True
        ):

            configured_email = st.secrets.get(
                "admin_email",
                ""
            )

            configured_password = st.secrets.get(
                "admin_password",
                ""
            )

            if not configured_email or not configured_password:

                st.error(
                    "Admin credentials are not configured. "
                    "Please configure .streamlit/secrets.toml."
                )

            elif (
                hmac.compare_digest(
                    admin_email.strip().lower(),
                    str(configured_email).strip().lower()
                )
                and hmac.compare_digest(
                    admin_password,
                    str(configured_password)
                )
            ):

                st.session_state.admin_logged_in = True

                st.success(
                    "Admin login successful!"
                )

                st.rerun()

            else:

                st.error(
                    "Invalid admin email or password."
                )


# =====================================
# ADMIN DASHBOARD PAGE
# =====================================

elif st.session_state.admin_logged_in:

    st.success("Welcome, Administrator!")

    show_admin_dashboard()

    st.divider()

    if st.button("Admin Logout"):

        st.session_state.admin_logged_in = False

        st.rerun()


# =====================================
# NORMAL USER PAGE
# =====================================

elif st.session_state.logged_in:

    st.success(
        f"Welcome, {st.session_state.username}!"
    )

    menu = st.radio(
        "Navigation",
        [
            "Job Analysis",
            "Prediction History"
        ],
        horizontal=True
    )

    # =================================
    # PREDICTION HISTORY
    # =================================

    if menu == "Prediction History":

        st.subheader(
            "📜 Your Prediction History"
        )

        history_records = get_history(
            st.session_state.username
        )

        if history_records:

            st.write(
                f"Total Analyses: {len(history_records)}"
            )

            for record in history_records:

                (
                    history_id,
                    job_description,
                    ml_result,
                    fake_probability,
                    risk_score,
                    risk_level,
                    analysis_date
                ) = record

                with st.expander(
                    f"Analysis #{history_id} - {analysis_date}"
                ):

                    st.write("### Job Advertisement")

                    st.write(job_description)

                    st.divider()

                    st.write("### Machine Learning Result")

                    if ml_result == "Potentially Fake Job":

                        st.error(
                            "🚨 Potentially Fake Job"
                        )

                    else:

                        st.success(
                            "✅ Likely Genuine Job"
                        )

                    st.metric(
                        "Estimated Fake-Job Probability",
                        f"{fake_probability}%"
                    )

                    st.divider()

                    st.write(
                        "### Rule-Based Risk Analysis"
                    )

                    st.metric(
                        "Scam Indicator Score",
                        f"{risk_score}/100"
                    )

                    if risk_level == "High Risk":

                        st.error("🚨 High Risk")

                    elif risk_level == "Medium Risk":

                        st.warning("⚠️ Medium Risk")

                    else:

                        st.success("✅ Low Risk")

                    st.caption(
                        f"Analysis Date: {analysis_date}"
                    )

        else:

            st.info(
                "No prediction history available yet. "
                "Analyse a job advertisement first."
            )

    # =================================
    # JOB ANALYSIS
    # =================================

    elif menu == "Job Analysis":

        st.subheader(
            "Job Advertisement Analysis"
        )

        st.write(
            "Paste a job advertisement below to check "
            "whether it contains possible scam indicators."
        )

        job_description = st.text_area(
            "Paste Job Advertisement",
            height=220,
            placeholder=(
                "Enter the complete job advertisement here..."
            )
        )

        if st.button(
            "🔎 Analyse Job Advertisement",
            use_container_width=True
        ):

            if job_description.strip():

                try:

                    # ML Prediction
                    ml_result, fake_probability = predict_job(
                        job_description
                    )

                    # Rule-Based Detection
                    score, risk, reasons = detect_scam(
                        job_description
                    )

                    # Save in Database
                    save_history(
                        st.session_state.username,
                        job_description,
                        ml_result,
                        fake_probability,
                        score,
                        risk
                    )

                    st.success(
                        "Analysis saved to history!"
                    )

                    # Save in Session
                    st.session_state.analysis_result = {

                        "ml_result": ml_result,

                        "fake_probability": fake_probability,

                        "score": score,

                        "risk": risk,

                        "reasons": reasons
                    }

                except FileNotFoundError as error:

                    st.error(str(error))

                except Exception as error:

                    st.error(
                        f"Analysis failed: {error}"
                    )

            else:

                st.warning(
                    "Please enter a job advertisement."
                )

        # ---------------------------------
        # DISPLAY ANALYSIS RESULT
        # ---------------------------------

        if st.session_state.analysis_result:

            result = st.session_state.analysis_result

            st.divider()

            st.subheader(
                "📊 AI Analysis Result"
            )

            st.write(
                "### Machine Learning Prediction"
            )

            if result["ml_result"] == "Potentially Fake Job":

                st.error(
                    "🚨 Potentially Fake Job"
                )

            else:

                st.success(
                    "✅ Likely Genuine Job"
                )

            st.metric(
                "Estimated Fake-Job Probability",
                f'{result["fake_probability"]}%'
            )

            st.progress(
                max(
                    0,
                    min(
                        100,
                        int(float(result["fake_probability"]))
                    )
                )
            )

            st.divider()

            st.write(
                "### Rule-Based Risk Analysis"
            )

            st.metric(
                "Scam Indicator Score",
                f'{result["score"]}/100'
            )

            if result["risk"] == "High Risk":

                st.error("🚨 High Risk")

            elif result["risk"] == "Medium Risk":

                st.warning("⚠️ Medium Risk")

            else:

                st.success("✅ Low Risk")

            if result["reasons"]:

                st.write(
                    "### Detected Scam Indicators"
                )

                for reason in result["reasons"]:

                    st.warning(reason)

            else:

                st.info(
                    "No listed scam indicators detected."
                )

            st.caption(
                "This is an automated screening result, "
                "not proof of fraud or a guarantee that "
                "the job is genuine. Always verify the employer."
            )

            if st.button("Clear Analysis"):

                st.session_state.analysis_result = None

                st.rerun()

    # =================================
    # USER LOGOUT
    # =================================

    st.divider()

    if st.button("Logout"):

        st.session_state.logged_in = False

        st.session_state.username = ""

        st.session_state.analysis_result = None

        st.rerun()
