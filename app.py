
import streamlit as st
import pandas as pd
from pathlib import Path

# -------------------------------
# 1. PAGE CONFIGURATION
# -------------------------------

st.set_page_config(
    page_title="COD Reconciliation",
    layout="wide"
)

st.title("Rider COD Cash Reconciliation")
st.write("Daily reconciliation of expected COD payments and actual rider collections.")


# -------------------------------
# 2. LOAD DATA
# -------------------------------

BASE_DIR = Path(__file__).resolve().parent

expected = pd.read_csv(BASE_DIR / "p2_expected_cod.csv")
collections = pd.read_csv(BASE_DIR / "p2_collections.csv")

for df in (expected, collections):
    df["shipment_id"] = df["shipment_id"].str.strip().str.upper()
    df["rider_id"] = df["rider_id"].str.strip().str.upper()

# Clean amount columns
expected["expected_amount"] = pd.to_numeric(
    expected["expected_amount"].astype(str).str.replace(",", "", regex=False),
    errors="coerce"
)

collections["amount"] = pd.to_numeric(
    collections["amount"].astype(str).str.replace(",", "", regex=False),
    errors="coerce"
)

# Handle invalid or missing amounts
expected["expected_amount"] = expected["expected_amount"].fillna(0)
collections["amount"] = collections["amount"].fillna(0)

collections["collected_at"] = pd.to_datetime(collections["collected_at"], errors="coerce")
collections = collections.sort_values("collected_at")
# -------------------------------
# 3. IDENTIFY DUPLICATES
# -------------------------------

duplicates = collections[
    collections.duplicated(subset=["shipment_id"], keep=False)
]

duplicate_ids = duplicates["shipment_id"].unique()

# Keep the first record for reconciliation.
# Duplicate records are flagged separately.
collections_unique = collections.drop_duplicates(
    subset=["shipment_id"],
    keep="first"
)


# -------------------------------
# 4. RECONCILIATION
# -------------------------------

reconciliation = pd.merge(
    expected,
    collections_unique,
    on="shipment_id",
    how="outer",
    suffixes=("_expected", "_collected"),
    indicator=True
)


# Determine mismatch reason
def get_reason(row):

    if row["_merge"] == "left_only":
        return "Missing collection"

    if row["_merge"] == "right_only":
        return "Unexpected collection"

    if row["shipment_id"] in duplicate_ids:
        return "Duplicate collection"

    if row["rider_id_expected"] != row["rider_id_collected"]:
        return "Rider mismatch"

    if row["amount"] < 0:
        return "Invalid negative collection"

    if row["expected_amount"] == row["amount"]:
        return "Matched"

    if row["amount"] < row["expected_amount"]:
        return "Under-collected"

    return "Over-collected"


reconciliation["reason"] = reconciliation.apply(
    get_reason, axis=1
)

# Calculate difference
reconciliation["difference"] = (
    reconciliation["expected_amount"].fillna(0)
    - reconciliation["amount"].fillna(0)
)


# -------------------------------
# 5. RIDER-WISE SUMMARY
# -------------------------------

expected_summary = (
    expected.groupby("rider_id")["expected_amount"]
    .sum()
    .reset_index()
)

# Exclude invalid negative collections from valid collected totals
valid_collections = collections_unique[
    collections_unique["amount"] >= 0
]

collected_summary = (
    valid_collections.groupby("rider_id")["amount"]
    .sum()
    .reset_index()
)

summary = pd.merge(
    expected_summary,
    collected_summary,
    on="rider_id",
    how="outer"
).fillna(0)

summary["difference"] = (
    summary["expected_amount"] - summary["amount"]
)

summary.columns = [
    "Rider",
    "Total Expected",
    "Total Collected",
    "Difference"
]

summary = summary.sort_values("Rider")


# -------------------------------
# 6. DASHBOARD SUMMARY
# -------------------------------

st.subheader("Overall Summary")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Expected",
    f"₹{summary['Total Expected'].sum():,.2f}"
)

col2.metric(
    "Total Collected",
    f"₹{summary['Total Collected'].sum():,.2f}"
)

col3.metric(
    "Difference",
    f"₹{summary['Difference'].sum():,.2f}"
)


# -------------------------------
# 7. RIDER-WISE REPORT
# -------------------------------

st.subheader("Rider-wise Reconciliation")

st.dataframe(
    summary,
    use_container_width=True,
    hide_index=True
)


# -------------------------------
# 8. SHIPMENT MISMATCH REPORT
# -------------------------------

st.subheader("Shipment Mismatches")

mismatches = reconciliation[
    reconciliation["reason"] != "Matched"
].copy()

display_columns = [
    "shipment_id",
    "rider_id_expected",
    "rider_id_collected",
    "expected_amount",
    "amount",
    "difference",
    "reason"
]

st.dataframe(
    mismatches[display_columns],
    use_container_width=True,
    hide_index=True
)


# -------------------------------
# 9. INDIVIDUAL RIDER DETAILS
# -------------------------------

st.subheader("Individual Rider Details")

riders = sorted(
    set(expected["rider_id"].dropna())
    | set(collections["rider_id"].dropna())
)

selected_rider = st.selectbox(
    "Select Rider",
    riders
)

rider_details = mismatches[
    (mismatches["rider_id_expected"] == selected_rider)
    | (
        mismatches["rider_id_expected"].isna()
        & (mismatches["rider_id_collected"] == selected_rider)
    )
]

st.write(f"Mismatch report for {selected_rider}")

st.dataframe(
    rider_details[display_columns],
    use_container_width=True,
    hide_index=True
)


# -------------------------------
# 10. DUPLICATE COLLECTION REPORT
# -------------------------------

st.subheader("Duplicate Collection Records")

st.write(
    "These shipments have multiple collection entries. "
    "Only the first entry is provisionally used in reconciliation."
)

st.dataframe(
    duplicates,
    use_container_width=True,
    hide_index=True
)
