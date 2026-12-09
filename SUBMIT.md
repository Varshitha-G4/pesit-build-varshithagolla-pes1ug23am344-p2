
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
AI couldn't cover few edge cases like:
- normalising ids, spaces can break the id or lowering the id is better
- reordered duplicate records table by time

## 4. One bug I hit and how I fixed it
AI couldn't cover few edge cases like:
normalising ids, spaces can break the id or lowering the id is better

## 5. What I would do with more time
- showing multiple reasons per shipment
- add test cases and check if all the edge cases are covered
- how many deliveries per day
