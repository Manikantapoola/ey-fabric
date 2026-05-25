import pandas as pd

def style_transaction_table(df, flagged_ids):
    """
    Applies CSS styling to the pandas DataFrame.
    Highlights rows that represent anomalies in light yellow.
    """
    if df.empty:
        return df
        
    def highlight_flagged(row):
        if str(row['transaction_id']) in flagged_ids:
            return ['background-color: #FFF9DB; border-bottom: 0.5px solid #E0DFDE;'] * len(row)
        return [''] * len(row)
        
    # Apply custom style
    styled = df.style.apply(highlight_flagged, axis=1)
    
    # We can format debit and credit as currency
    if 'debit' in df.columns:
        styled = styled.format({'debit': "${:,.2f}"})
    if 'credit' in df.columns:
        styled = styled.format({'credit': "${:,.2f}"})
    if 'date' in df.columns:
        # Check if date is datetime object
        if pd.api.types.is_datetime64_any_dtype(df['date']):
            styled = styled.format({'date': lambda x: x.strftime('%Y-%m-%d %H:%M:%S') if not pd.isnull(x) else ""})
            
    return styled

def style_flagged_only_table(df):
    """
    Styles the flagged-only table on Tab 3 with specific severity color highlights.
    """
    if df.empty:
        return df
        
    severity_colors = {
        'Critical': 'background-color: #FDE7E9; color: #A80000; font-weight: bold;',
        'High': 'background-color: #FFF4CE; color: #7A5B00; font-weight: bold;',
        'Medium': 'background-color: #FFF9DB; color: #665200;',
        'Low': 'background-color: #DFF6DD; color: #107C10;'
    }
    
    def highlight_severity(col):
        if col.name == 'severity':
            return [severity_colors.get(val, '') for val in col]
        return [''] * len(col)
        
    styled = df.style.apply(highlight_severity, axis=0)
    
    if 'debit' in df.columns:
        styled = styled.format({'debit': "${:,.2f}"})
    if 'credit' in df.columns:
        styled = styled.format({'credit': "${:,.2f}"})
    if 'date' in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df['date']):
            styled = styled.format({'date': lambda x: x.strftime('%Y-%m-%d %H:%M:%S') if not pd.isnull(x) else ""})
            
    return styled
