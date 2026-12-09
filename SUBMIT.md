
# COD Cash Reconciliation

## 1. How to run
Install dependencies:
pip install -r requirements.txt

Run the application:
streamlit run app.py

Open: http://localhost:8501

## 2. Assumptions I made
- shipment_id is treated as the unique identifier for each shipment.
- Missing collection records are treated as missing payments.
- Multiple collection records for the same shipment are flagged as duplicates. The first record is provisionally considered for reconciliation.
- Negative collection amounts are treated as invalid.
- Difference is calculated as Expected Amount - Collected Amount.
- Collections without a corresponding expected shipment are flagged as unexpected collections.

## 3. One thing the AI got wrong and how I caught it
The initial implementation did not handle duplicate collection records correctly. I inspected the merge output and noticed that duplicate shipments could inflate collected totals. I added duplicate detection and used only the first record provisionally.

## 4. One bug I hit and how I fixed it
Amounts containing commas, such as "1,250", were initially read as strings instead of numbers. I fixed this by removing commas and converting the columns to numeric values using Pandas.

## 5. What I would do with more time
- Add date-wise reconciliation and filtering.
- Improve duplicate transaction handling with manual verification.
- Add downloadable reconciliation reports.
- Add visual indicators for mismatches and collection status.
