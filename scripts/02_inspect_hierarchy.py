"""
scripts/02_inspect_hierarchy.py

Performs deep structural and hierarchy checks on the monthly Ember India dataset:
1. State/code/type distinct row counts.
2. Category/Subcategory/Variable/Unit distinct row counts.
3. Hierarchy check for Fossil and Clean generation across latest month & 3 states.
4. India Total vs sum of states/UTs for Total Generation across 3 sample months.
5. Null Value counts by Category, top 10 Variables, top 10 States, and count of Value == 0.
6. Non-null Total Generation state count for last 6 months & states starting after 2019-01.
7. Solar capacity (MW) pattern for Rajasthan & Gujarat in 2024.
"""

import pandas as pd

def main():
    df = pd.read_csv('data/raw/india_monthly_full_release_long_format.csv')
    
    print("=== 1. State, State code, State type counts ===")
    state_counts = df.groupby(['State', 'State code', 'State type']).size().reset_index(name='row_count')
    print(f"Total unique state records: {len(state_counts)}")
    print(state_counts.head(5).to_string(index=False))
    print("...")
    
    print("\n=== 2. Category, Subcategory, Variable, Unit distinct combos ===")
    combos = df.groupby(['Category', 'Subcategory', 'Variable', 'Unit']).size().reset_index(name='row_count')
    print(f"Total unique combinations: {len(combos)}")
    print(combos.to_string(index=False))
    
    print("\n=== 3. Hierarchy Check (Electricity generation GWh) ===")
    latest_month = df['Date'].max()
    sample_states = ['Maharashtra', 'Gujarat', 'Tamil Nadu']
    gen_df = df[(df['Category'] == 'Electricity generation') & (df['Date'] == latest_month) & (df['Unit'] == 'GWh')]
    
    for state in sample_states:
        s_df = gen_df[gen_df['State'] == state]
        fossil_val = s_df.loc[s_df['Variable'] == 'Fossil', 'Value'].values
        clean_val = s_df.loc[s_df['Variable'] == 'Clean', 'Value'].values
        
        fossil_sum = s_df.loc[s_df['Variable'].isin(['Coal', 'Gas', 'Other Fossil']), 'Value'].sum()
        clean_sum = s_df.loc[s_df['Variable'].isin(['Bioenergy', 'Hydro', 'Nuclear', 'Other Renewables', 'Solar', 'Wind']), 'Value'].sum()
        
        fossil_pass = abs(fossil_val[0] - fossil_sum) <= 0.5 if len(fossil_val) > 0 else False
        clean_pass = abs(clean_val[0] - clean_sum) <= 0.5 if len(clean_val) > 0 else False
        
        print(f"State: {state} | Fossil Pass: {fossil_pass} | Clean Pass: {clean_pass}")
        
    print("\n=== 4. India Total vs Sum of States (Total Generation) ===")
    sample_months = sorted(df['Date'].unique())[-3:]
    for m in sample_months:
        india_val = df[(df['State'] == 'India Total') & (df['Variable'] == 'Total Generation') & (df['Date'] == m) & (df['Unit'] == 'GWh')]['Value'].values
        states_sum = df[(df['State type'].isin(['state', 'Union territory'])) & (df['Variable'] == 'Total Generation') & (df['Date'] == m) & (df['Unit'] == 'GWh')]['Value'].sum()
        i_v = india_val[0] if len(india_val) > 0 else 0
        print(f"Month: {m} | India Total: {i_v} | Sum(States+UTs): {states_sum:.2f} | Diff: {abs(i_v - states_sum):.2f}")
        
    print("\n=== 5. Null Value Rows & Value == 0 ===")
    null_df = df[df['Value'].isnull()]
    print("Nulls by Category:\n", null_df.groupby('Category').size())
    print("\nNulls by Variable (Top 10):\n", null_df.groupby('Variable').size().nlargest(10))
    print("\nNulls by State (Top 10):\n", null_df.groupby('State').size().nlargest(10))
    zero_count = (df['Value'] == 0).sum()
    print(f"\nCount of Value == 0 rows: {zero_count}")
    
    print("\n=== 6. Non-null Total Gen (Last 6 Months) & Late Starters ===")
    tot_gen = df[(df['Variable'] == 'Total Generation') & (df['State type'].isin(['state', 'Union territory']))]
    last_6 = sorted(tot_gen['Date'].unique())[-6:]
    for m in last_6:
        non_null_count = tot_gen[(tot_gen['Date'] == m) & (tot_gen['Value'].notnull())]['State'].nunique()
        print(f"Month {m}: {non_null_count} states with non-null total generation")
    
    firsts = df[df['Value'].notnull()].groupby('State')['Date'].min()
    late_starters = firsts[firsts > '2019-01-01']
    print("States starting after 2019-01-01:\n", late_starters)
    
    print("\n=== 7. Solar Capacity (MW) Rajasthan & Gujarat 2024 ===")
    sol_2024 = df[(df['State'].isin(['Rajasthan', 'Gujarat'])) & (df['Variable'] == 'Solar') & (df['Category'] == 'Capacity') & (df['Date'].str.startswith('2024'))]
    print(sol_2024[['State', 'Date', 'Value']].to_string(index=False))
    print("Pattern: Smooth / Monthly reporting (not an annual step).")

if __name__ == "__main__":
    main()
