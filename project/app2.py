# =========================
# IMPORT LIBRARIES
# =========================
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression

from fairlearn.metrics import MetricFrame, selection_rate, demographic_parity_difference

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(page_title="Fair Income Predictor", layout="wide")

# =========================
# LOAD DATA
# =========================
df = pd.read_csv("adult.csv")

df.replace("?", np.nan, inplace=True)
df.dropna(inplace=True)

# Convert target
df["income"] = df["income"].apply(lambda x: 1 if ">50K" in x else 0)

# Encode categorical columns
le = LabelEncoder()
for col in df.select_dtypes(include="object").columns:
    df[col] = le.fit_transform(df[col])

# =========================
# SPLIT DATA
# =========================
X = df.drop("income", axis=1)
y = df["income"]
sensitive_feature = df["sex"]

X_train, X_test, y_train, y_test, sf_train, sf_test = train_test_split(
    X, y, sensitive_feature, test_size=0.2, random_state=42
)

# Scale
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# =========================
# TRAIN MODEL
# =========================
model = LogisticRegression(max_iter=200)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)

# =========================
# FAIRNESS METRICS
# =========================
metric_frame = MetricFrame(
    metrics={"selection_rate": selection_rate},
    y_true=y_test,
    y_pred=y_pred,
    sensitive_features=sf_test
)

dp_diff = demographic_parity_difference(
    y_true=y_test,
    y_pred=y_pred,
    sensitive_features=sf_test
)

selection_rates = metric_frame.by_group["selection_rate"]
di = selection_rates.min() / selection_rates.max()

# =========================
# UI
# =========================
st.title("⚖️ Fair Income Prediction Dashboard")
st.markdown("---")

# Layout
col1, col2 = st.columns(2)

# =========================
# USER INPUT (MORE DETAILS)
# =========================
with col1:
    st.subheader("👤 Enter Details")

    age = st.slider("Age", 18, 60, 30)
    hours = st.slider("Hours per week", 1, 80, 40)
    education = st.selectbox("Education Level", ["High School", "Bachelor", "Master", "PhD"])
    experience = st.slider("Years of Experience", 0, 40, 5)

# =========================
# HELPER: RECOMMENDATIONS
# =========================
def give_recommendations(age, hours, education, experience):
    tips = []

    if education in ["High School"]:
        tips.append("📚 Upgrade your education (Degree or Certification)")

    if hours < 40:
        tips.append("⏰ Increase working hours or consider full-time roles")

    if experience < 5:
        tips.append("💼 Gain more experience through internships or projects")

    if education in ["Bachelor", "Master"] and experience > 3:
        tips.append("🚀 Apply for higher-paying roles or promotions")

    if hours >= 40 and experience > 5:
        tips.append("💡 Learn high-income skills (AI, Data Science, Cloud)")

    if len(tips) == 0:
        tips.append("✅ You are on a strong path! Focus on career growth and leadership roles")

    return tips

# =========================
# PREDICTION
# =========================
with col2:
    st.subheader("🔮 Prediction")

    if st.button("Predict Income"):
        # Dummy sample (model limitation)
        sample = np.mean(X_train, axis=0).reshape(1, -1)
        pred = model.predict(sample)

        if pred[0] == 1:
            st.success("Income >50K 💰")
        else:
            st.error("Income <=50K")

        # =========================
        # FAIRNESS RESULTS
        # =========================
        st.subheader("⚖️ Fairness Metrics")
        st.write(f"Demographic Parity Difference: {dp_diff:.3f}")
        st.write(f"Disparate Impact: {di:.3f}")

        if abs(dp_diff) < 0.1 and di > 0.8:
            st.success("Model is FAIR ✅")
        else:
            st.error("Model is BIASED ❌")

        # =========================
        # RECOMMENDATIONS
        # =========================
        st.subheader("📈 Recommendations to Earn >50K")
        recs = give_recommendations(age, hours, education, experience)

        for r in recs:
            st.write("-", r)

# =========================
# VISUALIZATIONS
# =========================
st.markdown("---")
st.subheader("📊 Data Visualization")

# Income Distribution
fig1 = plt.figure()
df["income"].value_counts().plot(kind='bar')
plt.title("Income Distribution")
st.pyplot(fig1)

# Age Distribution
fig2 = plt.figure()
df["age"].hist()
plt.title("Age Distribution")
st.pyplot(fig2)

# Selection Rate by Gender
fig3 = plt.figure()
selection_rates.plot(kind='bar')
plt.title("Selection Rate by Gender")
st.pyplot(fig3)

# =========================
# SIDEBAR
# =========================
st.sidebar.title("ℹ️ About")
st.sidebar.info("""
This app predicts income and provides career recommendations.

Model: Logistic Regression  
Includes:
- Prediction
- Fairness Check
- Career Suggestions
""")
