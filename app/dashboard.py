import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import io

# --- Page Config ---
st.set_page_config(page_title="Health Risk Predictor App", layout="wide")

st.markdown(
    """
    <h2 style='text-align:center; color:#2E86C1;'>💟 Health Risk Predictor App</h2>
    <p style='text-align:center; font-size:16px;'>
    Enter your health details, track your history, and visualize your results.
    </p>
    """,
    unsafe_allow_html=True
)

# --- Multi-user Setup ---
st.sidebar.header("👤 User Login")
username = st.sidebar.text_input("Enter your username", value="guest")

if not username:
    st.warning("Please enter a username to continue.")
    st.stop()

# Create user-specific file
file_path = f"{username}_health_history.csv"

# --- Tabs Layout ---
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Health Prediction",
    "📂 Health History",
    "💡 Suggestions & Precautions",
    "📤 Export Reports"
])

# ================= TAB 1: Health Input & Prediction =================
with tab1:
    col_left, col_right = st.columns([1, 2])

    # --- Input Form ---
    with col_left:
        st.markdown("### 📝 Enter Health Details")
        with st.form("health_form", clear_on_submit=False):
            age = st.number_input("Age (years)", min_value=1, max_value=120, value=30)
            bmi = st.number_input("BMI", min_value=10.0, max_value=50.0, value=22.0)
            systolic = st.number_input("Systolic BP (mmHg)", min_value=80, max_value=200, value=120)
            diastolic = st.number_input("Diastolic BP (mmHg)", min_value=50, max_value=130, value=80)
            cholesterol = st.number_input("Cholesterol (mg/dL)", min_value=100, max_value=400, value=180)

            submitted = st.form_submit_button("🔍 Analyze My Health")

    # --- Prediction & Charts ---
    with col_right:
        if submitted:
            # --- Risk Calculation ---
            risk_score = (
                (bmi - 18.5) * 1.5 +
                (systolic - 120) * 0.5 +
                (diastolic - 80) * 0.7 +
                (cholesterol - 180) * 0.3 +
                (age - 30) * 0.2
            )
            risk_score = max(0, min(100, int(risk_score + 28)))

            # --- Risk Category ---
            if risk_score < 35:
                risk_text = f"{risk_score} (Low Risk)"
                color = "#28a745"
                icon = "🟢"
            elif risk_score < 70:
                risk_text = f"{risk_score} (Moderate Risk)"
                color = "#fd7e14"
                icon = "🟠"
            else:
                risk_text = f"{risk_score} (High Risk)"
                color = "#dc3545"
                icon = "🔴"

            # --- Styled Box ---
            st.markdown(f"""
            <div style='display:flex; align-items:center; margin-top:10px;'>
                <div style='background-color:{color};
                            color:white;
                            padding:10px 18px;
                            border-radius:10px;
                            font-weight:bold;
                            font-size:16px;'>
                    {icon} {risk_text}
                </div>
            </div>
            """, unsafe_allow_html=True)

            # --- Save health history ---
            df_new = pd.DataFrame([{
                "Age": age,
                "BMI": bmi,
                "Systolic": systolic,
                "Diastolic": diastolic,
                "Cholesterol": cholesterol,
                "Risk_Score": risk_score
            }])

            if os.path.exists(file_path):
                df_existing = pd.read_csv(file_path)
                df_all = pd.concat([df_existing, df_new], ignore_index=True)
            else:
                df_all = df_new

            df_all.to_csv(file_path, index=False)

            # --- Charts Layout ---
            chart_col1, chart_col2 = st.columns(2)

            # --- Gauge Chart ---
            with chart_col1:
                fig, ax = plt.subplots(figsize=(3.5, 3))
                ax.axis("equal")
                ax.pie(
                    [1, 1, 1],
                    colors=["green", "orange", "red"],
                    radius=1.2,
                    startangle=180,
                    counterclock=False,
                    wedgeprops={'width': 0.3}
                )
                # Needle
                angle = 180 - (risk_score / 100) * 180
                x = np.cos(np.radians(angle))
                y = np.sin(np.radians(angle))
                ax.plot([0, x], [0, y], color="black", linewidth=3)
                ax.add_patch(plt.Circle((0, 0), 0.05, color="black"))

                ax.text(0, -0.5, "Health Risk Score", ha="center", fontsize=10, weight="bold")
                ax.axis("off")
                st.pyplot(fig)

            # --- Bar Chart ---
            with chart_col2:
                metrics = ["BMI", "Systolic", "Diastolic", "Cholesterol"]
                values = [bmi, systolic, diastolic, cholesterol]

                fig, ax = plt.subplots(figsize=(4, 3))
                ax.bar(metrics, values, color="skyblue")

                # Healthy ranges
                ax.axhline(y=25, color="green", linestyle="--", label="Healthy BMI")
                ax.axhline(y=120, color="green", linestyle="--", label="Healthy Systolic")
                ax.axhline(y=80, color="blue", linestyle="--", label="Healthy Diastolic")
                ax.axhline(y=200, color="red", linestyle="--", label="Healthy Cholesterol")

                ax.set_title("Health Metrics vs Healthy Ranges")
                ax.set_ylabel("Values")
                ax.legend(fontsize=7)
                st.pyplot(fig)

# ================= TAB 2: Health History =================
with tab2:
    st.markdown("### 📂 Health History & Downloads")

    if os.path.exists(file_path):
        df_history = pd.read_csv(file_path)

        # --- Preview History Table ---
        st.markdown("#### 📊 Health History Preview")
        st.dataframe(df_history.tail(10), use_container_width=True)

        # --- Trend Line Chart ---
        st.markdown("#### 📈 Risk Score Trend Over Time")
        fig, ax = plt.subplots(figsize=(6, 2.8))  # compressed height
        ax.plot(df_history.index + 1, df_history["Risk_Score"], marker="o", color="purple")
        ax.set_xlabel("Record Number")
        ax.set_ylabel("Risk Score")
        ax.set_title("Trend of Health Risk Over Time")
        st.pyplot(fig)

        # --- Clear History Button ---
        if st.button("🗑️ Clear Health History"):
            os.remove(file_path)
            st.success("✅ Health history has been cleared.")
    else:
        st.info("No health history found yet. Submit your health data to create history.")

# ================= TAB 3: Suggestions & Precautions =================
with tab3:
    st.markdown("### 💡 Health Suggestions & Precautions")

    if os.path.exists(file_path):
        df_history = pd.read_csv(file_path)
        latest_risk = df_history["Risk_Score"].iloc[-1]

        if latest_risk < 35:
            risk_level = "Low Risk"
            color = "#28a745"
            icon = "✅"
            tips = [
                "🥗 Continue a balanced diet and regular exercise.",
                "⚖️ Maintain a healthy BMI and monitor vitals occasionally.",
                "💧 Stay hydrated and get sufficient sleep.",
                "🏃 Keep up your healthy habits!"
            ]
        elif latest_risk < 70:
            risk_level = "Moderate Risk"
            color = "#fd7e14"
            icon = "⚠️"
            tips = [
                "🩺 Consult your healthcare provider for guidance.",
                "🚫 Reduce salt, sugar, and processed foods.",
                "🏋️ Increase physical activity and manage stress.",
                "📊 Monitor blood pressure, cholesterol, and BMI regularly."
            ]
        else:
            risk_level = "High Risk"
            color = "#dc3545"
            icon = "❌"
            tips = [
                "👨‍⚕️ Consult a doctor immediately for a health assessment.",
                "💊 Follow prescribed medications and check-ups strictly.",
                "🥘 Avoid unhealthy foods and high-stress situations.",
                "📈 Regularly monitor your vital health metrics."
            ]

        tips_html = "".join([f"<li class='tip'>{tip}</li>" for tip in tips])

        st.markdown(f"""
        <style>
        .tip {{
            transition: transform 0.2s;
            margin-bottom: 5px;
        }}
        .tip:hover {{
            transform: scale(1.05);
            color: #fff;
        }}
        </style>

        <div style='background-color:{color}; padding:20px; border-radius:10px; color:white;'>
            <h3 style='margin:0'>{icon} {risk_level} ({latest_risk})</h3>
            <ul style='margin-top:10px;'>
                {tips_html}
            </ul>
        </div>
        """, unsafe_allow_html=True)

        # --- General Precautions ---
        st.markdown("""
        <div style='background-color:#f8f9fa; padding:15px; border-radius:10px; border:1px solid #ddd;'>
            <h4 style='margin:0; color:#343a40;'>⚠️ General Precautions</h4>
            <ul style='margin-top:10px; color:#343a40;'>
                <li>🩺 This tool provides an estimation of health risk, not a medical diagnosis.</li>
                <li>👨‍⚕️ Use results as a guide and consult your doctor for any concerns.</li>
                <li>📝 Keep your health history updated for better trend analysis.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("No health data found. Submit your health details in the 'Health Prediction' tab to get personalized suggestions.")

# ================= TAB 4: Export Reports =================
with tab4:
    st.markdown("### 📤 Export Your Health Reports")

    if os.path.exists(file_path):
        df_history = pd.read_csv(file_path)

        st.dataframe(df_history.tail(5), use_container_width=True)

        # --- Download as CSV ---
        csv_buffer = io.StringIO()
        df_history.to_csv(csv_buffer, index=False)
        st.download_button(
            label="⬇️ Download as CSV",
            data=csv_buffer.getvalue(),
            file_name=f"{username}_health_history.csv",
            mime="text/csv"
        )

        # --- Download as Excel ---
        try:
            from io import BytesIO
            import importlib

            if importlib.util.find_spec("openpyxl") is not None:
                excel_buffer = BytesIO()
                with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                    df_history.to_excel(writer, index=False, sheet_name="Health History")

                st.download_button(
                    label="⬇️ Download as Excel",
                    data=excel_buffer.getvalue(),
                    file_name=f"{username}_health_history.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            else:
                st.warning("⚠️ Excel export requires `openpyxl`. Install it with `pip install openpyxl`.")
        except Exception as e:
            st.error(f"Excel export not available: {e}")
    else:
        st.info("No health data found. Submit your health details to generate exportable reports.")
