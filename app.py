import streamlit as st
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import re
import os

st.set_page_config(page_title="Stock Market Dashboard", layout="wide")

st.title("Big Data - Stock Market Data Pipeline")
st.write("End-to-end workflow: Upload → Inspect → Normalize Schema → Clean/Transform → Aggregate → Visualize")

# --- Step 1: Upload File ---
file = st.file_uploader("Upload your stock_market.csv file", type=["csv"])

if file:
    df = pd.read_csv(file)

    # --- Step 2: Inspect Data ---
    st.subheader("Data Inspection")
    st.write(f"**Dataset Shape:** {df.shape[0]} rows × {df.shape[1]} columns")
    st.dataframe(df.head())

    schema = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str),
        "Non-Null Count": df.notnull().sum(),
        "Missing Count": df.isnull().sum(),
        "Unique Values": [df[col].nunique() for col in df.columns]
    })
    st.dataframe(schema)

    st.bar_chart(df.isna().sum().sort_values(ascending=False))

    # --- Step 3: Normalize Schema ---
    st.subheader("Schema Normalization")

    def normalize_column_name(col):
        col = col.strip()
        col = col.replace(" ", "_")
        col = re.sub(r'[^0-9a-zA-Z_]', '', col)
        return col.lower()

    df.columns = [normalize_column_name(c) for c in df.columns]

    null_values = ["", " ", "na", "n/a", "null", "none", "nan", "NaN", "N/A", "NA"]
    df.replace(null_values, np.nan, inplace=True)

    for col in df.select_dtypes(include='object').columns:
        df[col] = df[col].astype(str).str.strip()

    date_cols = [c for c in df.columns if "date" in c.lower()]
    for col in date_cols:
        df[col] = pd.to_datetime(df[col], errors="coerce").dt.strftime("%Y-%m-%d")

    st.success("Schema normalization completed successfully.")
    st.dataframe(df.head())

    # --- Step 4: Define Target Schema & Clean/Transform ---
    st.subheader("🧹 Data Cleaning & Transformation")

    target_schema = {
        "trade_date": "datetime64[ns]",
        "ticker": "string",
        "open_price": "float",
        "close_price": "float",
        "volume": "int",
        "sector": "string",
        "currency": "string",
        "exchange": "string"
    }

    # Apply schema
    for col, dtype in target_schema.items():
        if col in df.columns:
            try:
                if "datetime" in dtype:
                    df[col] = pd.to_datetime(df[col], errors="coerce")
                elif dtype == "float":
                    df[col] = pd.to_numeric(df[col], errors="coerce")
                elif dtype == "int":
                    df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
                else:
                    df[col] = df[col].astype("string")
            except Exception as e:
                st.warning(f"Could not cast {col}: {e}")

    # Drop duplicate rows
    before = len(df)
    df.drop_duplicates(inplace=True)
    after = len(df)
    st.write(f"Removed {before - after} duplicate rows.")

    # Save cleaned data as parquet
    cleaned_path = "cleaned.parquet"
    df.to_parquet(cleaned_path, index=False)
    st.success(f"Cleaned data saved as {cleaned_path}")

    # --- Step 5: Aggregations ---
    st.subheader("Create Aggregations")

    # 1. Daily average close price by ticker
    agg1 = df.groupby(["trade_date", "ticker"])["close_price"].mean().reset_index()
    agg1_path = "agg1_daily_avg_close.parquet"
    agg1.to_parquet(agg1_path, index=False)

    # 2. Total volume by sector
    agg2 = df.groupby("sector")["volume"].sum().reset_index()
    agg2_path = "agg2_volume_by_sector.parquet"
    agg2.to_parquet(agg2_path, index=False)

    # 3. Simple daily return by ticker
    df_sorted = df.sort_values(["ticker", "trade_date"])
    df_sorted["daily_return"] = df_sorted.groupby("ticker")["close_price"].pct_change()
    agg3 = df_sorted[["trade_date", "ticker", "daily_return"]].dropna()
    agg3_path = "agg3_daily_return.parquet"
    agg3.to_parquet(agg3_path, index=False)

    st.success("Aggregations created and saved successfully.")

    # --- Step 6: Visualization of Aggregates ---
    st.subheader("Visualization of Aggregates")

    agg_choice = st.selectbox("Choose an aggregation to visualize", ["Daily Avg Close", "Volume by Sector", "Daily Return"])
    if agg_choice == "Daily Avg Close":
        df_viz = pd.read_parquet(agg1_path)
        tickers = st.multiselect("Select Tickers", sorted(df_viz["ticker"].unique()))
        date_range = st.date_input("Select Date Range", [])
        filtered = df_viz.copy()

        if tickers:
            filtered = filtered[filtered["ticker"].isin(tickers)]
        if len(date_range) == 2:
            start, end = date_range
            filtered = filtered[(filtered["trade_date"] >= pd.to_datetime(start)) & (filtered["trade_date"] <= pd.to_datetime(end))]

        fig, ax = plt.subplots(figsize=(10,5))
        sns.lineplot(data=filtered, x="trade_date", y="close_price", hue="ticker", ax=ax)
        plt.title("Daily Average Close Price by Ticker")
        st.pyplot(fig)

    elif agg_choice == "Volume by Sector":
        df_viz = pd.read_parquet(agg2_path)
        fig, ax = plt.subplots(figsize=(8,5))
        sns.barplot(data=df_viz, x="sector", y="volume", palette="viridis", ax=ax)
        plt.title("Total Volume by Sector")
        plt.xticks(rotation=30)
        st.pyplot(fig)

    else:
        df_viz = pd.read_parquet(agg3_path)
        tickers = st.multiselect("Select Tickers", sorted(df_viz["ticker"].unique()))
        filtered = df_viz[df_viz["ticker"].isin(tickers)] if tickers else df_viz

        fig, ax = plt.subplots(figsize=(10,5))
        sns.lineplot(data=filtered, x="trade_date", y="daily_return", hue="ticker", ax=ax)
        plt.title("Daily Return by Ticker")
        plt.axhline(0, color="gray", linestyle="--")
        st.pyplot(fig)

else:
    st.info("Please upload your stock_market.csv file to begin.")