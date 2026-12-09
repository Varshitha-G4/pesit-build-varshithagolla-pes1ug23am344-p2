
import streamlit as st
import pandas as pd
from pathlib import Path

# What we're doing:
# 1. Path(__file__).parent ensures files load from your repository folder, not a fixed laptop path.
# 2. read_csv() loads both datasets.
# 3. str.replace() removes thousand separators.
# 4. pd.to_numeric() converts amounts into numbers.
# 5. st.dataframe() displays the data in your browser.

st.set_page_config(page_title="COD Reconciliation", layout="wide")

st.title("Rider COD Cash Reconciliation")

# Load CSV files from the project directory
BASE_DIR = Path(__file__).resolve().parent

expected = pd.read_csv(BASE_DIR / "p2_expected_cod.csv")
collections = pd.read_csv(BASE_DIR / "p2_collections.csv")

# Clean amount columns (handle values like "1,250")
expected["expected_amount"] = pd.to_numeric(
    expected["expected_amount"].astype(str).str.replace(",", "", regex=False)
)

collections["amount"] = pd.to_numeric(
    collections["amount"].astype(str).str.replace(",", "", regex=False)
)

st.subheader("Expected COD Data")
st.dataframe(expected)

st.subheader("Actual Collections Data")
st.dataframe(collections)
