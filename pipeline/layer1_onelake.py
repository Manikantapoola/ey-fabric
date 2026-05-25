import pandas as pd
import numpy as np
import io
import os

class OneLakeLayer:
    def run(self, file_or_path):
        """
        Simulates Microsoft Fabric OneLake ingestion.
        Loads CSV or Excel data, validates schema, cleans data, and returns a summary.
        
        Returns: {
            'df': cleaned DataFrame,
            'rows': int,
            'cols': int,
            'schema_valid': bool,
            'issues': list of strings,
            'file_size_kb': float
        }
        """
        issues = []
        schema_valid = True
        file_size_kb = 0.0
        
        # 1. Load Data and compute file size
        try:
            if isinstance(file_or_path, str):
                # Standard path
                if not os.path.exists(file_or_path):
                    raise FileNotFoundError(f"File not found: {file_or_path}")
                file_size_kb = os.path.getsize(file_or_path) / 1024.0
                
                if file_or_path.endswith('.xlsx') or file_or_path.endswith('.xls'):
                    df = pd.read_excel(file_or_path)
                else:
                    df = pd.read_csv(file_or_path)
            else:
                # Streamlit uploaded file buffer
                # Compute file size from buffer size
                file_or_path.seek(0, 2) # Go to end
                file_size_kb = file_or_path.tell() / 1024.0
                file_or_path.seek(0) # Reset to beginning
                
                # Check extension
                name = getattr(file_or_path, 'name', 'uploaded_file.csv')
                if name.endswith('.xlsx') or name.endswith('.xls'):
                    df = pd.read_excel(file_or_path)
                else:
                    df = pd.read_csv(file_or_path)
        except Exception as e:
            return {
                'df': pd.DataFrame(),
                'rows': 0,
                'cols': 0,
                'schema_valid': False,
                'issues': [f"Error loading file: {str(e)}"],
                'file_size_kb': 0.0
            }
            
        # 2. Schema Validation
        required_cols = [
            'date', 'transaction_id', 'account_code', 
            'account_name', 'debit', 'credit', 
            'description', 'auditor_id'
        ]
        
        existing_cols = list(df.columns)
        missing_cols = [c for c in required_cols if c not in existing_cols]
        
        if missing_cols:
            schema_valid = False
            issues.append(f"Missing required columns: {', '.join(missing_cols)}")
            # Try to build/realign columns or populate with defaults
            for c in missing_cols:
                if c in ['debit', 'credit']:
                    df[c] = 0.0
                elif c == 'date':
                    df[c] = pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
                else:
                    df[c] = "N/A"
        
        # 3. Clean and Parse Columns
        # Date column parsing
        try:
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
            null_dates = df['date'].isnull().sum()
            if null_dates > 0:
                issues.append(f"Found {null_dates} rows with invalid dates. Filled with current timestamp.")
                df['date'] = df['date'].fillna(pd.Timestamp.now())
        except Exception as e:
            schema_valid = False
            issues.append(f"Failed to parse 'date' column as datetime: {str(e)}")
            df['date'] = pd.Timestamp.now()
            
        # Debit and Credit casting
        for col in ['debit', 'credit']:
            try:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0.0).astype(float)
            except Exception as e:
                issues.append(f"Failed to cast '{col}' column to numeric: {str(e)}")
                df[col] = 0.0

        # Fill text field NaNs
        df['description'] = df['description'].fillna("").astype(str)
        df['auditor_id'] = df['auditor_id'].fillna("UNKNOWN").astype(str)
        df['account_code'] = df['account_code'].fillna("UNKNOWN").astype(str)
        df['account_name'] = df['account_name'].fillna("UNKNOWN").astype(str)
        df['transaction_id'] = df['transaction_id'].fillna("UNKNOWN").astype(str)
        
        return {
            'df': df,
            'rows': len(df),
            'cols': len(df.columns),
            'schema_valid': schema_valid,
            'issues': issues,
            'file_size_kb': round(file_size_kb, 2)
        }
