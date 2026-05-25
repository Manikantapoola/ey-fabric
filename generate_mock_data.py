import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

# Create data directory if it doesn't exist
os.makedirs("data", exist_ok=True)

# Seed for reproducibility
np.random.seed(42)

# Account names and codes mappings
accounts = {
    "1010": "Cash",
    "1200": "Accounts Receivable",
    "4000": "Revenue",
    "5000": "Operating Expenses",
    "2000": "Accounts Payable",
    "3000": "Retained Earnings"
}

rows = []
base_date = datetime(2026, 1, 1)

# Generate baseline normal transactions (about 20 transaction groups, each having 2 entries: debit and credit)
# Total rows will be around 40, and then we inject specific anomalies to reach 50 rows.
txn_counter = 1000

# Normal entries
for i in range(18):
    txn_id = f"TXN-{txn_counter}"
    txn_counter += 1
    
    # Random date between Jan 1 and March 31, 2026
    days_offset = np.random.randint(0, 90)
    # Most transactions during business hours (9 AM - 5 PM)
    hour = np.random.randint(9, 18)
    minute = np.random.randint(0, 60)
    txn_date = base_date + timedelta(days=days_offset, hours=hour, minutes=minute)
    
    amount = float(np.random.randint(500, 15000))
    auditor = f"AUD-00{np.random.randint(1, 4)}"
    
    # Pick a random debit account and credit account
    acct_codes = list(accounts.keys())
    deb_acct = np.random.choice(acct_codes)
    cre_acct = np.random.choice([c for c in acct_codes if c != deb_acct])
    
    desc = f"Payment for invoice {np.random.randint(10000, 99999)}"
    
    # Row 1: Debit
    rows.append({
        "date": txn_date.strftime("%Y-%m-%d %H:%M:%S"),
        "transaction_id": txn_id,
        "account_code": deb_acct,
        "account_name": accounts[deb_acct],
        "debit": amount,
        "credit": 0.0,
        "description": desc,
        "auditor_id": auditor
    })
    # Row 2: Credit
    rows.append({
        "date": txn_date.strftime("%Y-%m-%d %H:%M:%S"),
        "transaction_id": txn_id,
        "account_code": cre_acct,
        "account_name": accounts[cre_acct],
        "debit": 0.0,
        "credit": amount,
        "description": desc,
        "auditor_id": auditor
    })

# Now let's inject SPECIFIC ANOMALIES to reach exactly 50 rows.
# Currently we have 36 rows. We need 14 more rows.

# 1. 3 Round-number debits ($10000, $50000, $100000)
# These will be individual transactions (with credits to balance them, so 6 rows)
round_amounts = [10000.0, 50000.0, 100000.0]  # Note: 50000 and 100000 will also act as statistical outliers
for ramt in round_amounts:
    txn_id = f"TXN-{txn_counter}"
    txn_counter += 1
    
    days_offset = np.random.randint(0, 90)
    txn_date = base_date + timedelta(days=days_offset, hours=10, minutes=0)
    auditor = f"AUD-00{np.random.randint(1, 4)}"
    
    desc = f"Special project year-end funding"
    
    # Debit
    rows.append({
        "date": txn_date.strftime("%Y-%m-%d %H:%M:%S"),
        "transaction_id": txn_id,
        "account_code": "5000", # Operating Expenses
        "account_name": "Operating Expenses",
        "debit": ramt,
        "credit": 0.0,
        "description": desc,
        "auditor_id": auditor
    })
    # Credit
    rows.append({
        "date": txn_date.strftime("%Y-%m-%d %H:%M:%S"),
        "transaction_id": txn_id,
        "account_code": "1010", # Cash
        "account_name": "Cash",
        "debit": 0.0,
        "credit": ramt,
        "description": desc,
        "auditor_id": auditor
    })

# That is 6 more rows. Total = 42 rows.

# 2. 2 Duplicate transaction IDs (we can have a transaction where the ID is duplicated)
# Let's say TXN-9999 is used twice in completely different entries. That adds 4 rows (or 2 distinct TXNs with same ID)
# Let's add them
for i in range(2): # 2 transaction groups (4 rows) sharing the SAME ID
    txn_id = "TXN-DUP-888" # Same ID
    txn_date = base_date + timedelta(days=15 + i*30, hours=14, minutes=15)
    auditor = "AUD-002"
    amount = 4500.0 + i*500.0
    
    rows.append({
        "date": txn_date.strftime("%Y-%m-%d %H:%M:%S"),
        "transaction_id": txn_id,
        "account_code": "1200",
        "account_name": "Accounts Receivable",
        "debit": amount,
        "credit": 0.0,
        "description": f"Duplicate transaction entry A-{i}",
        "auditor_id": auditor
    })
    rows.append({
        "date": txn_date.strftime("%Y-%m-%d %H:%M:%S"),
        "transaction_id": txn_id,
        "account_code": "4000",
        "account_name": "Revenue",
        "debit": 0.0,
        "credit": amount,
        "description": f"Duplicate transaction entry B-{i}",
        "auditor_id": auditor
    })

# That is 4 more rows. Total = 46 rows.

# 3. 4 Rows with missing descriptions
# Let's create two normal-like transactions (4 rows) but with description set to None or empty.
for i in range(2):
    txn_id = f"TXN-{txn_counter}"
    txn_counter += 1
    
    days_offset = np.random.randint(0, 90)
    txn_date = base_date + timedelta(days=days_offset, hours=11, minutes=30)
    auditor = "AUD-003"
    amount = 1250.0
    
    # Debit
    rows.append({
        "date": txn_date.strftime("%Y-%m-%d %H:%M:%S"),
        "transaction_id": txn_id,
        "account_code": "1010",
        "account_name": "Cash",
        "debit": amount,
        "credit": 0.0,
        "description": "", # Empty string
        "auditor_id": auditor
    })
    # Credit
    rows.append({
        "date": txn_date.strftime("%Y-%m-%d %H:%M:%S"),
        "transaction_id": txn_id,
        "account_code": "1200",
        "account_name": "Accounts Receivable",
        "debit": 0.0,
        "credit": amount,
        "description": None, # None / missing
        "auditor_id": auditor
    })

# That is 4 rows with missing descriptions. Total rows = 50. Excellent!

# Wait, let's check statistical outliers. Outliers are transactions that are far from normal.
# The 50,000 and 100,000 transactions we added earlier perfectly act as statistical outliers, as they are way larger
# than the typical $500 - $15,000 range.
# What about off-hours? Let's make sure 2 of these transactions occur on weekends or late at night (e.g. 2:00 AM Sunday)
# Let's modify the date of two of our normal transactions to be off-hours.
# Row index 0 and 1 (TXN-1000) - Let's set it to 2026-01-04 02:15:00 (Sunday at 2 AM)
rows[0]['date'] = "2026-01-04 02:15:00"
rows[1]['date'] = "2026-01-04 02:15:00"

# Also, let's include one intentional debit/credit imbalance anomaly (e.g. debit is $1000, credit is $900).
# Let's make the last transaction group (TXN-1004) unbalanced.
# Row 48 is debit, row 49 is credit.
rows[48]['debit'] = 1250.0
rows[49]['credit'] = 1200.0  # Imbalance of $50!

# Save as CSV
df = pd.DataFrame(rows)
df.to_csv("data/sample_journal_entries.csv", index=False)
print(f"Generated sample dataset with {len(df)} rows.")
