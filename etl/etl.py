import pandas as pd
from sqlalchemy import create_engine
import numpy as np

DB_USER = "postgres"
DB_PASSWORD = "qwerty"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "insurance_pipeline"

engine = create_engine(
    f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)


def extract():
    df = pd.read_csv("../data/raw/insurance.csv")
    print(f"Загружено строк: {len(df)}")
    return df


def load_raw(df):
    df_raw = df.copy().astype(str)
    df_raw.to_sql(
        name="insurance",
        schema="raw",
        con=engine,
        if_exists="replace",
        index=False
    )
    print(f"Raw слой заполнен: {len(df_raw)} строк")


def transform(df):
    df_clean = df.copy()

    before = len(df_clean)
    df_clean = df_clean.drop_duplicates()
    print(f"Удалено дублей: {before - len(df_clean)}")

    df_clean["age"] = df_clean["age"].astype(int)
    df_clean["bmi"] = df_clean["bmi"].astype(float).round(2)
    df_clean["children"] = df_clean["children"].astype(int)
    df_clean["charges"] = df_clean["charges"].astype(float).round(2)

    df_clean["smoker"] = df_clean["smoker"].map({"yes": True, "no": False})

    before = len(df_clean)
    df_clean = df_clean[df_clean["age"] > 0]
    df_clean = df_clean[df_clean["bmi"] > 0]
    df_clean = df_clean[df_clean["charges"] > 0]
    print(f"Удалено аномалий: {before - len(df_clean)}")

    df_clean["age_group"] = pd.cut(
        df_clean["age"],
        bins=[0, 25, 35, 45, 55, 100],
        labels=["18-25", "26-35", "36-45", "46-55", "55+"]
    ).astype(str)

    mean_charges = df_clean["charges"].mean()
    df_clean["is_fraud"] = df_clean["charges"] > (mean_charges * 3)

    print(f"Подозрительных выплат: {df_clean['is_fraud'].sum()}")
    print(f"После чистки: {len(df_clean)} строк")

    return df_clean


def load_staging(df_clean):
    df_staging = df_clean[[
        "age", "sex", "bmi", "children",
        "smoker", "region", "charges"
    ]].copy()

    df_staging.to_sql(
        name="insurance",
        schema="staging",
        con=engine,
        if_exists="replace",
        index=False
    )
    print(f"Staging слой заполнен: {len(df_staging)} строк")


def load_mart(df_clean):
    region_stats = df_clean.groupby("region").agg(
        total_patients=("age", "count"),
        avg_charges=("charges", "mean"),
        max_charges=("charges", "max"),
        min_charges=("charges", "min"),
        smoker_count=("smoker", "sum"),
        avg_bmi=("bmi", "mean")
    ).round(2).reset_index()

    region_stats.to_sql(
        name="region_stats",
        schema="mart",
        con=engine,
        if_exists="replace",
        index=False
    )
    print(f"mart.region_stats: {len(region_stats)} строк")

    age_stats = df_clean.groupby("age_group").agg(
        total_patients=("age", "count"),
        avg_charges=("charges", "mean"),
        avg_bmi=("bmi", "mean"),
        smoker_pct=("smoker", lambda x: round(x.sum() / len(x) * 100, 2))
    ).round(2).reset_index()

    age_stats.to_sql(
        name="age_group_stats",
        schema="mart",
        con=engine,
        if_exists="replace",
        index=False
    )
    print(f"mart.age_group_stats: {len(age_stats)} строк")

    fraud_df = df_clean[df_clean["is_fraud"] == True][[
        "charges", "region", "age", "smoker"
    ]].copy()

    fraud_df["fraud_reason"] = fraud_df.apply(
        lambda r: f"Выплата {r['charges']}$ превышает средний показатель в 3 раза",
        axis=1
    )

    fraud_df[["fraud_reason", "charges"]].to_sql(
        name="fraud_flags",
        schema="mart",
        con=engine,
        if_exists="replace",
        index=False
    )
    print(f"mart.fraud_flags: {len(fraud_df)} подозрительных случаев")


if __name__ == "__main__":
    df_raw = extract()
    load_raw(df_raw)

    df_clean = transform(df_raw)
    load_staging(df_clean)
    load_mart(df_clean)

    print("ETL завершён успешно")
