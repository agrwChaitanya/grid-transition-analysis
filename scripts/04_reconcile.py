"""
scripts/04_reconcile.py

Performs reconciliation checks across monthly and yearly datasets:
A. 2019-2024 annual total generation reconciliation (36-state monthly sum vs yearly file vs India total).
B. Jan-Nov 2024 and 2025 monthly 36-state sum vs India total row max absolute difference.
C. Count of state-months where nine fuel sum differs from Total generation by >0.5 GWh.
D. Nov 2024 and 2025 India total solar capacity vs 36-state sum vs Others row.
E. National headline check (India total, Jan-Nov 2024 vs Jan-Nov 2025) for Total, Fossil, Coal, Solar generation.
"""

import pandas as pd

def main():
    # Load raw and clean datasets
    df_m = pd.read_csv("data/raw/india_monthly_full_release_long_format.csv")
    df_y = pd.read_csv("data/raw/india_yearly_full_release_long_format.csv")
    gen_clean = pd.read_csv("data/clean/generation.csv")
    gen_agg = pd.read_csv("data/clean/generation_aggregates.csv")

    states_36_mask = (df_m['State type'].isin(['state', 'Union territory'])) & (df_m['State'] != 'Others')
    df_m['year'] = pd.to_datetime(df_m['Date']).dt.year

    print("=== A. Annual Reconciliation (2019-2024) ===")
    m_tot = df_m[states_36_mask & (df_m['Category']=='Electricity generation') & (df_m['Variable']=='Total Generation')]
    m_sum = m_tot.groupby('year')['Value'].sum()
    
    y_states = df_y[(df_y['State type'].isin(['state', 'Union territory'])) & (df_y['State'] != 'Others') & (df_y['Category']=='Electricity generation') & (df_y['Variable']=='Total Generation')]
    y_sum = y_states.groupby('Year')['Value'].sum()

    y_india = df_y[(df_y['State type']=='total') & (df_y['Category']=='Electricity generation') & (df_y['Variable']=='Total Generation')].set_index('Year')['Value']

    for yr in range(2019, 2025):
        ms = m_sum.get(yr, 0)
        ys = y_sum.get(yr, 0)
        ind = y_india.get(yr, 0)
        pct_diff = abs(ms - ind) / ind * 100 if ind != 0 else 0
        flag = "FLAG >0.5%" if pct_diff > 0.5 else "OK"
        print(f"{yr}: Monthly 36-state={ms:.1f}, Yearly 36-state={ys:.1f}, India Total={ind:.1f}, Diff%={pct_diff:.3f}% [{flag}]")

    print("\n=== B. Jan-Nov Monthly Reconciliation ===")
    for yr in [2024, 2025]:
        dates = [f'{yr}-{m:02d}-01' for m in range(1, 12)]
        sub = df_m[(df_m['Date'].isin(dates)) & (df_m['Category']=='Electricity generation') & (df_m['Variable']=='Total Generation') & (df_m['Unit']=='GWh')]
        s36 = sub.loc[states_36_mask].groupby('Date')['Value'].sum()
        ind = sub[sub['State type']=='total'].set_index('Date')['Value']
        max_diff = (s36 - ind).abs().max()
        print(f"Jan-Nov {yr} max abs difference (36-state sum vs India Total): {max_diff:.3f} GWh")

    print("\n=== C. Fuel Sum vs Total Generation Check ===")
    fuels = ['Bioenergy', 'Coal', 'Gas', 'Hydro', 'Nuclear', 'Other Fossil', 'Other Renewables', 'Solar', 'Wind']
    fuel_sum = gen_clean[gen_clean['fuel'].isin(fuels)].groupby(['state', 'date'])['generation_gwh'].sum().reset_index()
    tot_gen = gen_agg[gen_agg['aggregate']=='Total Generation'][['state', 'date', 'value']].rename(columns={'value': 'total_gen'})
    merged = pd.merge(fuel_sum, tot_gen, on=['state', 'date'], how='inner')
    diff_count = len(merged[(merged['generation_gwh'] - merged['total_gen']).abs() > 0.5])
    print(f"State-months where fuel sum differs from Total generation by >0.5 GWh: {diff_count}")

    print("\n=== D. Solar Capacity Gap Check (Nov 2024 & Nov 2025) ===")
    for dt in ['2024-11-01', '2025-11-01']:
        c_sub = df_m[(df_m['Date']==dt) & (df_m['Category']=='Capacity') & (df_m['Variable']=='Solar') & (df_m['Unit']=='MW')]
        s36_cap = c_sub.loc[states_36_mask, 'Value'].sum()
        others_cap = c_sub.loc[c_sub['State']=='Others', 'Value'].values[0] if len(c_sub[c_sub['State']=='Others']) > 0 else 0
        india_cap = c_sub.loc[c_sub['State type']=='total', 'Value'].values[0] if len(c_sub[c_sub['State type']=='total']) > 0 else 0
        gap = india_cap - s36_cap
        print(f"{dt}: India Total={india_cap}, 36-State Sum={s36_cap}, Gap={gap:.2f}, Others={others_cap}, Equal? {abs(gap - others_cap) < 1e-5}")

    print("\n=== E. National Headline Check (Jan-Nov 2024 vs Jan-Nov 2025) ===")
    d24 = [f'2024-{m:02d}-01' for m in range(1, 12)]
    d25 = [f'2025-{m:02d}-01' for m in range(1, 12)]
    india_gwh = (df_m['State type'] == 'total') & (df_m['Unit'] == 'GWh') & (df_m['Category'] == 'Electricity generation')
    vars_chk = ['Total Generation', 'Fossil', 'Coal', 'Solar']
    v24 = df_m[(df_m['Date'].isin(d24)) & india_gwh & (df_m['Variable'].isin(vars_chk))].groupby('Variable')['Value'].sum()
    v25 = df_m[(df_m['Date'].isin(d25)) & india_gwh & (df_m['Variable'].isin(vars_chk))].groupby('Variable')['Value'].sum()
    res = pd.DataFrame({'Jan-Nov 2024': v24, 'Jan-Nov 2025': v25})
    res['Pct Change %'] = (res['Jan-Nov 2025'] - res['Jan-Nov 2024']) / res['Jan-Nov 2024'] * 100
    print(res.to_string())

if __name__ == "__main__":
    main()
