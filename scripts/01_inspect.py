"""
scripts/01_inspect.py

Inspects raw Ember India monthly and yearly datasets.
Prints summary statistics: columns and data types, unique values for categories/variables/units,
state counts, date/year ranges, latest complete month, null counts, and duplicate rows.
"""

import pandas as pd

def inspect_dataset(file_path, dataset_name, date_col):
    print(f"=== {dataset_name} Dataset Inspection ===")
    df = pd.read_csv(file_path)
    
    # Shape & Dtypes summary
    print(f"Shape: {df.shape}")
    print("Dtypes:", {col: str(dtype) for col, dtype in df.dtypes.items()})
    
    # Unique values for categorical columns (metric/fuel category/unit)
    print("Categories:", df['Category'].unique().tolist())
    print("Subcategories:", df['Subcategory'].unique().tolist())
    print("Variables (Fuel/Metric):", df['Variable'].unique().tolist())
    print("Units:", df['Unit'].unique().tolist())
    
    # State count & Date/Year range
    print(f"State count: {df['State'].nunique()}")
    print(f"Date range: {df[date_col].min()} to {df[date_col].max()}")
    
    if date_col == 'Date':
        dates = pd.to_datetime(df['Date'], errors='coerce')
        print(f"Latest complete month: {dates.max().strftime('%Y-%m')}")
        
    # Null counts and duplicate rows
    null_counts = df.isnull().sum()
    print("Null counts (>0):", {col: int(val) for col, val in null_counts[null_counts > 0].items()})
    print(f"Duplicate rows: {df.duplicated().sum()}")
    print("-" * 50)

if __name__ == "__main__":
    inspect_dataset("data/raw/india_monthly_full_release_long_format.csv", "Monthly", "Date")
    inspect_dataset("data/raw/india_yearly_full_release_long_format.csv", "Yearly", "Year")
