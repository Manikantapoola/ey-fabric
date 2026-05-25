import pandas as pd
import numpy as np

class SparkTransformLayer:
    def run(self, df):
        """
        Simulates Microsoft Fabric Spark notebook transformation.
        Runs aggregations and computes KPIs, flags anomalies, and ranks by severity.
        
        Returns: {
            'kpis': dict of computed KPIs,
            'by_account': DataFrame (account aggregations),
            'by_month': DataFrame (monthly aggregations),
            'by_auditor': DataFrame (auditor aggregations),
            'flagged_df': DataFrame (anomalies with flag_type, severity, and risk_score),
            'anomaly_counts': dict by severity
        }
        """
        if df.empty:
            return {
                'kpis': {},
                'by_account': pd.DataFrame(),
                'by_month': pd.DataFrame(),
                'by_auditor': pd.DataFrame(),
                'flagged_df': pd.DataFrame(),
                'anomaly_counts': {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0}
            }

        # 1. Flag Anomalies (Row-by-row and Group-by-group analysis)
        flagged_records = []
        
        # 1.1 Compute statistics for outliers (based on positive amounts)
        amounts = df[df['debit'] > 0]['debit'].tolist() + df[df['credit'] > 0]['credit'].tolist()
        if amounts:
            mean_amt = np.mean(amounts)
            std_amt = np.std(amounts) if np.std(amounts) > 0 else 1.0
        else:
            mean_amt, std_amt = 0.0, 1.0
            
        # 1.2 Group-level calculations
        # Check duplicate transaction IDs (count of transaction IDs in dataset)
        txn_id_counts = df['transaction_id'].value_counts()
        
        # Check Debit/Credit imbalance per transaction_id
        grouped = df.groupby('transaction_id')
        imbalanced_txns = {}
        for name, group in grouped:
            sum_debit = group['debit'].sum()
            sum_credit = group['credit'].sum()
            if abs(sum_debit - sum_credit) > 0.01:
                imbalanced_txns[name] = {
                    'debit': sum_debit,
                    'credit': sum_credit,
                    'diff': abs(sum_debit - sum_credit)
                }

        # 1.3 Scan each row to identify anomalies
        for idx, row in df.iterrows():
            row_flags = []
            max_risk = 0
            
            # Anomaly 1: Round Number
            amt = max(row['debit'], row['credit'])
            if amt > 0 and amt >= 1000 and amt % 1000 == 0:
                # Multiple of 10000 is High, multiple of 1000 is Medium
                severity = "High" if amt % 10000 == 0 else "Medium"
                risk_score = 3 if severity == "High" else 2
                row_flags.append({
                    'flag_type': 'Round Number',
                    'severity': severity,
                    'risk_score': risk_score,
                    'details': f"Amount ${amt:,.2f} is a round number"
                })
                
            # Anomaly 2: Duplicate Transaction ID
            txn_id = row['transaction_id']
            # Normal double entry has exactly 2 rows for a transaction ID.
            # If a transaction ID appears more than 2 times, it represents a duplicate/split anomaly
            if txn_id_counts[txn_id] > 2:
                row_flags.append({
                    'flag_type': 'Duplicate ID',
                    'severity': 'High',
                    'risk_score': 3,
                    'details': f"Transaction ID '{txn_id}' appears {txn_id_counts[txn_id]} times"
                })
                
            # Anomaly 3: Missing Description
            desc = str(row['description']).strip()
            if not desc or desc.lower() in ['nan', 'none', 'null', 'n/a', '']:
                row_flags.append({
                    'flag_type': 'Missing Desc',
                    'severity': 'Low',
                    'risk_score': 1,
                    'details': "Description field is missing or empty"
                })
                
            # Anomaly 4: Statistical Outlier
            if amt > 0:
                z_score = (amt - mean_amt) / std_amt
                if z_score > 2.5:
                    severity = "Critical" if amt >= 100000 else "High"
                    risk_score = 4 if severity == "Critical" else 3
                    row_flags.append({
                        'flag_type': 'Statistical Outlier',
                        'severity': severity,
                        'risk_score': risk_score,
                        'details': f"Amount ${amt:,.2f} is a statistical outlier (Z-Score: {z_score:.2f})"
                    })
                    
            # Anomaly 5: Off-Hours (Weekend or late night)
            dt = row['date']
            if isinstance(dt, pd.Timestamp):
                is_weekend = dt.weekday() >= 5  # 5 is Saturday, 6 is Sunday
                is_night = dt.hour < 8 or dt.hour >= 18 # Outside 8 AM - 6 PM
                if is_weekend or is_night:
                    reason = "weekend" if is_weekend else "late night"
                    if is_weekend and is_night:
                        reason = "weekend late night"
                    row_flags.append({
                        'flag_type': 'Off-Hours',
                        'severity': 'Medium',
                        'risk_score': 2,
                        'details': f"Processed on {dt.strftime('%A')} at {dt.strftime('%H:%M')} ({reason})"
                    })
                    
            # Anomaly 6: Debit/Credit Imbalance
            if txn_id in imbalanced_txns:
                info = imbalanced_txns[txn_id]
                row_flags.append({
                    'flag_type': 'Imbalance',
                    'severity': 'Critical',
                    'risk_score': 4,
                    'details': f"Transaction is imbalanced. Debits: ${info['debit']:,.2f}, Credits: ${info['credit']:,.2f} (Diff: ${info['diff']:,.2f})"
                })
                
            # If any flag is triggered, record it (if multiple flags, take the one with the highest risk score)
            if row_flags:
                # Sort flags by risk_score descending
                row_flags.sort(key=lambda x: x['risk_score'], reverse=True)
                primary_flag = row_flags[0]
                
                flagged_records.append({
                    'transaction_id': row['transaction_id'],
                    'date': row['date'],
                    'account_code': row['account_code'],
                    'account_name': row['account_name'],
                    'debit': row['debit'],
                    'credit': row['credit'],
                    'description': row['description'],
                    'auditor_id': row['auditor_id'],
                    'flag_type': primary_flag['flag_type'],
                    'severity': primary_flag['severity'],
                    'risk_score': primary_flag['risk_score'],
                    'details': primary_flag['details']
                })

        flagged_df = pd.DataFrame(flagged_records)
        
        # 2. Compute Aggregations
        # 2.1 By Account
        by_account = df.groupby('account_name').agg(
            total_debit=('debit', 'sum'),
            total_credit=('credit', 'sum'),
            txn_count=('transaction_id', 'count')
        ).reset_index()
        by_account['total_amount'] = by_account['total_debit'] + by_account['total_credit']
        by_account = by_account.sort_values(by='total_debit', ascending=False)
        
        # 2.2 By Month
        # Get month name
        df_month = df.copy()
        df_month['month_name'] = df_month['date'].dt.strftime('%B')
        df_month['month_num'] = df_month['date'].dt.month
        by_month = df_month.groupby(['month_num', 'month_name']).agg(
            total_debit=('debit', 'sum'),
            total_credit=('credit', 'sum'),
            txn_count=('transaction_id', 'count')
        ).reset_index().sort_values(by='month_num')
        
        # 2.3 By Auditor
        by_auditor = df.groupby('auditor_id').agg(
            txn_count=('transaction_id', 'count'),
            total_debit=('debit', 'sum'),
            total_credit=('credit', 'sum')
        ).reset_index()
        
        # 3. Compute KPI Metrics
        total_debit = float(df['debit'].sum())
        total_credit = float(df['credit'].sum())
        txn_count = len(df)
        
        # Anomaly rate calculations
        total_flagged_rows = len(flagged_df)
        anomaly_rate = (total_flagged_rows / txn_count * 100) if txn_count > 0 else 0.0
        
        # Debit/Credit ratio
        debit_credit_ratio = (total_credit / total_debit) if total_debit > 0 else 1.0
        
        # Transaction velocity (average transaction count per day)
        unique_days = df['date'].dt.date.nunique()
        txn_velocity = (txn_count / unique_days) if unique_days > 0 else 0.0
        
        kpis = {
            'total_debit': total_debit,
            'total_credit': total_credit,
            'net_position': total_debit - total_credit,
            'txn_count': txn_count,
            'avg_debit': float(df[df['debit'] > 0]['debit'].mean()) if len(df[df['debit'] > 0]) > 0 else 0.0,
            'max_debit': float(df['debit'].max()),
            'anomaly_rate': round(anomaly_rate, 1),
            'debit_credit_ratio': round(debit_credit_ratio, 4),
            'txn_velocity': round(txn_velocity, 1)
        }
        
        # 4. Count anomalies by severity
        anomaly_counts = {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0}
        if not flagged_df.empty:
            counts = flagged_df['severity'].value_counts()
            for sev in anomaly_counts.keys():
                anomaly_counts[sev] = int(counts.get(sev, 0))
                
        return {
            'kpis': kpis,
            'by_account': by_account,
            'by_month': by_month,
            'by_auditor': by_auditor,
            'flagged_df': flagged_df,
            'anomaly_counts': anomaly_counts
        }
