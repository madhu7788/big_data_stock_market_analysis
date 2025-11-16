# Big Data - Stock Market Data Pipeline

This project implements a full **data cleaning and visualization pipeline** for stock market data using **Python, Pandas, PyArrow, and Streamlit**.  
It covers every step from raw CSV ingestion to cleaned parquet files and interactive dashboards.

## Steps

### 1. Load Raw Data

- Upload `stock_market.csv` through the Streamlit app.
- Display dataset shape, preview rows, and schema.
- Show missing value counts and data types.

### 2. Schema Normalization

- Converted headers to snake_case
- Removed unwanted symbols and spaces
- Standardized missing value formats
- Fixed dates to YYYY-MM-DD
- Trimmed all text columns

### 3. Data Cleaning

- Enforced target schema for each column
- Converted numeric and date fields
- Removed duplicate rows
- Saved cleaned dataset as `data/cleaned.parquet`

### 4. Aggregations

Generated three parquet files:

- `agg1_daily_avg_close.parquet`
- `agg2_volume_by_sector.parquet`
- `agg3_daily_return.parquet`

## 📊 Streamlit Dashboard

Includes:

- Raw data preview
- Schema normalization
- Cleaned data preview
- Aggregations
- Visual charts with filters

## 📂 Project Structure

big-data-stock-market-analysis/
│
├── app.py
├── requirements.txt
│
├── data/
│ ├── stock_market.csv
│ ├── cleaned.parquet
│ ├── agg1_daily_avg_close.parquet
│ ├── agg2_volume_by_sector.parquet
│ ├── agg3_daily_return.parquet
│
└── screenshots/
├── inspection_preview.png
├── normalization_step.png
├── cleaned_summary.png
├── aggregations_plot.png
├── streamlit_dashboard.png

## ▶ Running the App

pip install -r requirements.txt  
streamlit run app.py

Upload `data/stock_market.csv` when prompted.

## ✨ Author

Tera Madhusudhan Reddy  
Graduate Student — Data Science  
Rowan University
