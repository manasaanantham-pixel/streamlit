
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from fairlearn.metrics import MetricFrame, selection_rate, demographic_parity_difference

st.set_page_config(page_title="Fair Income Predictor", layout="wide")

df = pd.read_csv("C:/Users/manas/OneDrive/Documents/Desktop/python/project/adult.csv")
df.replace("?", np.nan, inplace=True)
df.dropna(inplace=True)


df["income"] = df["income"].apply(lambda x: 1 if ">50K" in x else 0)


le = LabelEncoder()
for col in df.select_dtypes(include="object").columns:
    df[col] = le.fit_transform(df[col])


X = df.drop("income", axis=1)
y = df["income"]
sensitive_feature = df["sex"]

X_train, X_test, y_train, y_test, sf_train, sf_test = train_test_split(
    X, y, sensitive_feature, test_size=0.2, random_state=42
)


scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)


model = LogisticRegression(max_iter=200)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)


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


st.title("⚖️ Fair Income Prediction System")
st.markdown("---")

col1, col2 = st.columns(2)


with col1:
    st.subheader("👤 Enter Details")

    age = st.slider("Age", 18, 60, 30)
    hours = st.slider("Hours per week", 1, 80, 40)
    experience = st.slider("Years of Experience", 0, 40, 5)

    education = st.selectbox("Education", ["HS-grad", "Bachelors", "Masters", "Doctorate"])
    occupation = st.selectbox("Occupation", ["Tech", "Sales", "Exec", "Labor"])
    marital = st.selectbox("Marital Status", ["Single", "Married", "Divorced"])


def recommendations(age, hours, education, experience):
    tips = []

    if education == "HS-grad":
        tips.append("📚 Upgrade your education")
    if hours < 40:
        tips.append("⏰ Work more hours")
    if experience < 5:
        tips.append("💼 Gain more experience")
    if education in ["Masters", "Doctorate"]:
        tips.append("🚀 Apply for high-paying roles")

    if not tips:
        tips.append("✅ You are on a strong path!")

    return tips


with col2:
    st.subheader("🔮 Prediction")

    if st.button("Predict Income"):
        score = 0

        if education in ["Masters", "Doctorate"]:
            score += 2
        elif education == "Bachelors":
            score += 1

        if hours > 45:
            score += 1
        if experience > 10:
            score += 1
        if occupation == "Exec":
            score += 2
        if marital == "Married":
            score += 1

        if score >= 4:
            st.success("Income >50K 💰")
        else:
            st.error("Income <=50K")

        # Fairness
        st.subheader("⚖️ Fairness Metrics")
        st.write(f"Demographic Parity Difference: {dp_diff:.3f}")
        st.write(f"Disparate Impact: {di:.3f}")

        if abs(dp_diff) < 0.1 and di > 0.8:
            st.success("Model is FAIR ✅")
        else:
            st.error("Model is BIASED ❌")

        # Recommendations
        st.subheader("📈 Recommendations")
        recs = recommendations(age, hours, education, experience)
        for r in recs:
            st.write("-", r)


st.markdown("---")
st.subheader("📊 Data Visualization")

fig1 = plt.figure()
df["income"].value_counts().plot(kind='bar')
plt.title("Income Distribution")
st.pyplot(fig1)

fig2 = plt.figure()
df["age"].hist()
plt.title("Age Distribution")
st.pyplot(fig2)

fig3 = plt.figure()
selection_rates.plot(kind='bar')
plt.title("Selection Rate by Gender")
st.pyplot(fig3)

st.sidebar.title("ℹ️ About Project")
st.sidebar.info("""
Fair Income Prediction System

Features:
- Income Prediction
- Fairness Check
- Career Recommendations
""")
