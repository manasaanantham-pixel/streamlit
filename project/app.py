# =========================
# IMPORT LIBRARIES
# =========================
import streamlit as st
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression

from fairlearn.metrics import MetricFrame, selection_rate, demographic_parity_difference

# =========================
# LOAD DATA
# =========================
df = pd.read_csv("C:/Users/manas/OneDrive/Documents/Desktop/python/project/adult.csv")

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
model = LogisticRegression()
model.fit(X_train, y_train)

y_pred = model.predict(X_test)

# =========================
# FAIRNESS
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
# STREAMLIT UI
# =========================
st.title("⚖️ Fair Income Prediction")

st.write("Enter details to predict income:")

age = st.slider("Age", 18, 60, 30)
hours = st.slider("Hours per week", 1, 80, 40)

if st.button("Predict"):
    sample = X_test[0].reshape(1, -1)
    pred = model.predict(sample)

    if pred[0] == 1:
        st.success("Income >50K")
    else:
        st.error("Income <=50K")

    st.subheader("Fairness Check")

    st.write("Demographic Parity Difference:", round(dp_diff, 3))
    st.write("Disparate Impact:", round(di, 3))

    if abs(dp_diff) < 0.1 and di > 0.8:
        st.success("Model is FAIR")
    else:
        st.error("Model is BIASED")
        