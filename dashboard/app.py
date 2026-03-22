import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import matplotlib.pyplot as plt
import seaborn as sns

DB_USER = "postgres"
DB_PASSWORD = "qwerty"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "insurance_pipeline"

engine = create_engine(
    f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

st.set_page_config(page_title="Medical Insurance Analytics", layout="wide")
st.title("Medical Insurance Analytics Pipeline")
st.markdown("Аналитика страховых выплат | Data Engineering Pet Project")

df = pd.read_sql("SELECT * FROM staging.insurance", engine)
region_stats = pd.read_sql("SELECT * FROM mart.region_stats", engine)
age_stats = pd.read_sql("SELECT * FROM mart.age_group_stats", engine)
fraud = pd.read_sql("SELECT * FROM mart.fraud_flags", engine)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Всего пациентов", len(df))
col2.metric("Средняя выплата", f"${df['charges'].mean():,.0f}")
col3.metric("Макс. выплата", f"${df['charges'].max():,.0f}")
col4.metric("Фрод случаев", len(fraud))

st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Средние выплаты по регионам")
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.barplot(data=region_stats, x="region", y="avg_charges", ax=ax)
    ax.set_xlabel("Регион")
    ax.set_ylabel("Средняя выплата ($)")
    st.pyplot(fig)

with col2:
    st.subheader("Курильщики vs Некурильщики")
    smoker_data = df.groupby("smoker")["charges"].mean().reset_index()
    smoker_data["smoker"] = smoker_data["smoker"].map({True: "Курильщик", False: "Некурильщик"})
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.barplot(data=smoker_data, x="smoker", y="charges", ax=ax)
    ax.set_xlabel("")
    ax.set_ylabel("Средняя выплата ($)")
    st.pyplot(fig)

st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Выплаты по возрастным группам")
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.barplot(data=age_stats, x="age_group", y="avg_charges", ax=ax)
    ax.set_xlabel("Возрастная группа")
    ax.set_ylabel("Средняя выплата ($)")
    st.pyplot(fig)

with col2:
    st.subheader("Влияние BMI на выплаты")
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.scatterplot(data=df, x="bmi", y="charges", hue="smoker", ax=ax, alpha=0.5)
    ax.set_xlabel("BMI")
    ax.set_ylabel("Выплата ($)")
    st.pyplot(fig)

st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Процент курильщиков по регионам")
    fig, ax = plt.subplots(figsize=(8, 4))
    smoker_pct = df.groupby("region").apply(
        lambda x: round(x["smoker"].sum() / len(x) * 100, 2)
    ).reset_index()
    smoker_pct.columns = ["region", "smoker_pct"]
    sns.barplot(data=smoker_pct, x="region", y="smoker_pct", ax=ax)
    ax.set_xlabel("Регион")
    ax.set_ylabel("% курильщиков")
    st.pyplot(fig)

with col2:
    st.subheader("Выплаты по полу и курению")
    fig, ax = plt.subplots(figsize=(8, 4))
    gender_smoke = df.groupby(["sex", "smoker"])["charges"].mean().reset_index()
    gender_smoke["smoker"] = gender_smoke["smoker"].map({True: "Курильщик", False: "Некурильщик"})
    sns.barplot(data=gender_smoke, x="sex", y="charges", hue="smoker", ax=ax)
    ax.set_xlabel("Пол")
    ax.set_ylabel("Средняя выплата ($)")
    st.pyplot(fig)

st.markdown("---")
st.subheader("Подозрительные выплаты (Фрод детекция)")
st.dataframe(fraud.sort_values("charges", ascending=False), use_container_width=True)

st.markdown("---")
st.subheader("Сырые данные")
region_filter = st.selectbox("Фильтр по региону", ["Все"] + list(df["region"].unique()))
if region_filter != "Все":
    df = df[df["region"] == region_filter]
st.dataframe(df, use_container_width=True)
