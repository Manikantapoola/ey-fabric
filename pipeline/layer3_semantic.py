import pandas as pd
import numpy as np

class SemanticModelLayer:
    def run(self, df, spark_result):
        """
        Simulates Power BI semantic model (star schema).
        Constructs a structured star schema from flat transactional data.
        
        Returns: {
            'fact_transactions': DataFrame,
            'dim_account': DataFrame,
            'dim_date': DataFrame,
            'dim_auditor': DataFrame,
            'measures': dict of measure definitions,
            'data_summary': dict (for Claude API context)
        }
        """
        if df.empty:
            return {
                'fact_transactions': pd.DataFrame(),
                'dim_account': pd.DataFrame(),
                'dim_date': pd.DataFrame(),
                'dim_auditor': pd.DataFrame(),
                'measures': {},
                'data_summary': {}
            }

        # 1. Build Dimension: Account
        # Classify account_type based on account code prefixes
        def get_account_type(code):
            code_str = str(code)
            if code_str.startswith('1'):
                return 'Asset'
            elif code_str.startswith('2'):
                return 'Liability'
            elif code_str.startswith('3'):
                return 'Equity'
            elif code_str.startswith('4'):
                return 'Revenue'
            elif code_str.startswith('5'):
                return 'Expense'
            return 'Other'

        unique_accounts = df[['account_code', 'account_name']].drop_duplicates()
        dim_account = unique_accounts.copy()
        dim_account['account_type'] = dim_account['account_code'].apply(get_account_type)
        dim_account = dim_account.reset_index(drop=True)

        # 2. Build Dimension: Date
        unique_dates = df['date'].drop_duplicates()
        dim_date = pd.DataFrame({'date': unique_dates})
        dim_date['month'] = dim_date['date'].dt.strftime('%B')
        dim_date['month_num'] = dim_date['date'].dt.month
        dim_date['quarter'] = dim_date['date'].dt.to_period('Q').astype(str)
        dim_date['year'] = dim_date['date'].dt.year
        dim_date['day_of_week'] = dim_date['date'].dt.strftime('%A')
        dim_date = dim_date.reset_index(drop=True)

        # 3. Build Dimension: Auditor
        auditor_agg = spark_result['by_auditor']
        dim_auditor = auditor_agg.copy()

        # 4. Build Fact Table: Transactions
        # Keep transaction records and map foreign keys
        fact_transactions = df.copy()
        # Add a primary key index
        fact_transactions['fact_key'] = range(1, len(fact_transactions) + 1)

        # 5. Build Semantic Measures
        kpis = spark_result['kpis']
        by_month = spark_result['by_month']
        
        # Calculate debit variance (percentage change month over month)
        debit_variance = 0.0
        if len(by_month) >= 2:
            try:
                # Calculate simple variance between first and last recorded months in the dataset
                sorted_months = by_month.sort_values('month_num')
                m1_val = sorted_months.iloc[0]['total_debit']
                m2_val = sorted_months.iloc[-1]['total_debit']
                if m1_val > 0:
                    debit_variance = ((m2_val - m1_val) / m1_val) * 100
            except Exception:
                debit_variance = 0.0
        
        measures = {
            'total_debit': kpis['total_debit'],
            'total_credit': kpis['total_credit'],
            'net_position': kpis['net_position'],
            'anomaly_rate': kpis['anomaly_rate'],
            'debit_variance_pct': round(debit_variance, 1),
            'credit_ratio': kpis['debit_credit_ratio'],
            'transaction_count': kpis['txn_count'],
            'max_debit': kpis['max_debit']
        }

        # 6. Build Data Summary for Claude API Context (Structured and compact)
        top_accounts = spark_result['by_account'].head(3).to_dict(orient='records')
        flagged_summary = []
        if not spark_result['flagged_df'].empty:
            # Pick a subset of interesting flagged rows to summarize
            flagged_summary = spark_result['flagged_df'][[
                'transaction_id', 'account_name', 'debit', 'credit', 'flag_type', 'severity', 'details'
            ]].head(15).to_dict(orient='records')

        data_summary = {
            'kpis': {
                'total_debits': f"${kpis['total_debit']:,.2f}",
                'total_credits': f"${kpis['total_credit']:,.2f}",
                'net_imbalance': f"${kpis['net_position']:,.2f}",
                'total_transactions': kpis['txn_count'],
                'anomaly_rate': f"{kpis['anomaly_rate']}%",
                'debit_credit_ratio': kpis['debit_credit_ratio']
            },
            'anomaly_counts': spark_result['anomaly_counts'],
            'top_accounts_by_volume': top_accounts,
            'auditor_summaries': spark_result['by_auditor'].to_dict(orient='records'),
            'monthly_summaries': spark_result['by_month'].to_dict(orient='records'),
            'flagged_anomalies_sample': flagged_summary
        }

        return {
            'fact_transactions': fact_transactions,
            'dim_account': dim_account,
            'dim_date': dim_date,
            'dim_auditor': dim_auditor,
            'measures': measures,
            'data_summary': data_summary
        }
