"""
scripts/03_clean.py

Cleans Ember India monthly and yearly datasets:
1. Prints every filter and its row count.
2. Identifies and splits 36 real states/UTs, India Total, and Others.
3. Writes clean CSVs for generation, generation aggregates, capacity, capacity aggregates, and emissions intensity.
4. Adds is_null flag and actual calendar hours_in_month.
5. Prints summary of row counts, nulls in Jan-Nov 2024/2025, and month coverage confirmation.
"""

import pandas as pd
import numpy as np
import os

def main():
    print("=== Loading Raw Datasets ===")
    monthly_path = "data/raw/india_monthly_full_release_long_format.csv"
    yearly_path = "data/raw/india_yearly_full_release_long_format.csv"
    
    df_m = pd.read_csv(monthly_path)
    df_y = pd.read_csv(yearly_path)
    print(f"Raw monthly rows: {len(df_m)}")
    print(f"Raw yearly rows: {len(df_y)}")

    # Filter 1: Identify India Total rows
    india_total_mask = (df_m['State type'] == 'total') | (df_m['State'] == 'India Total')
    df_india = df_m[india_total_mask].copy()
    print(f"Filter: India Total rows -> Count: {len(df_india)}")
    print(f"Identified India Total exact names: {df_india['State'].unique().tolist()}")

    # Filter 2: Identify Others rows
    others_mask = df_m['State'] == 'Others'
    df_others = df_m[others_mask].copy()
    print(f"Filter: Others rows -> Count: {len(df_others)}")
    print(f"Identified Others exact names: {df_others['State'].unique().tolist()}")

    # Filter 3: Identify 36 real states/UTs rows
    states_uts_mask = (df_m['State type'].isin(['state', 'Union territory'])) & (df_m['State'] != 'Others')
    df_states = df_m[states_uts_mask].copy()
    print(f"Filter: 36 real states/UTs rows -> Count: {len(df_states)}")
    print(f"Number of unique real states/UTs: {df_states['State'].nunique()} (expected 36)")

    # Verify no rows dropped silently
    total_accounted = len(df_india) + len(df_others) + len(df_states)
    print(f"Total accounted monthly rows: {total_accounted} (matches raw: {len(df_m) == total_accounted})")

    # Add year, month, hours_in_month, and is_null flag to monthly data
    dates = pd.to_datetime(df_states['Date'])
    df_states['year'] = dates.dt.year
    df_states['month'] = dates.dt.month
    df_states['hours_in_month'] = dates.dt.days_in_month * 24
    df_states['is_null'] = df_states['Value'].isnull()

    os.makedirs("data/clean", exist_ok=True)

    # Define nine fuel categories
    fuels = ['Bioenergy', 'Coal', 'Gas', 'Hydro', 'Nuclear', 'Other Fossil', 'Other Renewables', 'Solar', 'Wind']

    # Filter 4: Generation 9 fuel rows (GWh)
    f_gen_mask = (df_states['Category'] == 'Electricity generation') & (df_states['Unit'] == 'GWh') & (df_states['Variable'].isin(fuels))
    df_gen = df_states[f_gen_mask].copy()
    print(f"Filter: Generation 9 fuels (GWh) -> Count: {len(df_gen)}")
    
    gen_out = pd.DataFrame({
        'state': df_gen['State'],
        'date': df_gen['Date'],
        'year': df_gen['year'],
        'month': df_gen['month'],
        'fuel': df_gen['Variable'],
        'generation_gwh': df_gen['Value'],
        'is_null': df_gen['is_null'],
        'hours_in_month': df_gen['hours_in_month']
    })
    gen_out.to_csv("data/clean/generation.csv", index=False)

    # Filter 5: Generation Aggregates
    f_agg_mask = (df_states['Category'] == 'Electricity generation') & (~df_states['Variable'].isin(fuels))
    df_gen_agg = df_states[f_agg_mask].copy()
    print(f"Filter: Generation Aggregates -> Count: {len(df_gen_agg)}")
    
    gen_agg_out = pd.DataFrame({
        'state': df_gen_agg['State'],
        'date': df_gen_agg['Date'],
        'year': df_gen_agg['year'],
        'month': df_gen_agg['month'],
        'aggregate': df_gen_agg['Variable'],
        'unit': df_gen_agg['Unit'],
        'value': df_gen_agg['Value'],
        'is_null': df_gen_agg['is_null'],
        'hours_in_month': df_gen_agg['hours_in_month']
    })
    gen_agg_out.to_csv("data/clean/generation_aggregates.csv", index=False)

    # Filter 6: Capacity 9 fuel rows (MW)
    c_cap_mask = (df_states['Category'] == 'Capacity') & (df_states['Unit'] == 'MW') & (df_states['Variable'].isin(fuels))
    df_cap = df_states[c_cap_mask].copy()
    print(f"Filter: Capacity 9 fuels (MW) -> Count: {len(df_cap)}")
    
    cap_out = pd.DataFrame({
        'state': df_cap['State'],
        'date': df_cap['Date'],
        'year': df_cap['year'],
        'month': df_cap['month'],
        'fuel': df_cap['Variable'],
        'capacity_mw': df_cap['Value'],
        'is_null': df_cap['is_null'],
        'hours_in_month': df_cap['hours_in_month']
    })
    cap_out.to_csv("data/clean/capacity.csv", index=False)

    # Filter 7: Capacity Aggregates
    c_agg_mask = (df_states['Category'] == 'Capacity') & (~df_states['Variable'].isin(fuels))
    df_cap_agg = df_states[c_agg_mask].copy()
    print(f"Filter: Capacity Aggregates -> Count: {len(df_cap_agg)}")
    
    cap_agg_out = pd.DataFrame({
        'state': df_cap_agg['State'],
        'date': df_cap_agg['Date'],
        'year': df_cap_agg['year'],
        'month': df_cap_agg['month'],
        'aggregate': df_cap_agg['Variable'],
        'unit': df_cap_agg['Unit'],
        'value': df_cap_agg['Value'],
        'is_null': df_cap_agg['is_null'],
        'hours_in_month': df_cap_agg['hours_in_month']
    })
    cap_agg_out.to_csv("data/clean/capacity_aggregates.csv", index=False)

    # Filter 8: Emissions Intensity
    e_mask = (df_states['Category'] == 'Power sector emissions') & (df_states['Variable'] == 'CO2 intensity')
    df_emis = df_states[e_mask].copy()
    print(f"Filter: Emissions Intensity (CO2 intensity) -> Count: {len(df_emis)}")
    
    emis_out = pd.DataFrame({
        'state': df_emis['State'],
        'date': df_emis['Date'],
        'year': df_emis['year'],
        'month': df_emis['month'],
        'co2_intensity_gco2_kwh': df_emis['Value'],
        'is_null': df_emis['is_null'],
        'hours_in_month': df_emis['hours_in_month']
    })
    emis_out.to_csv("data/clean/emissions_intensity.csv", index=False)

    # Print summary (max 50 lines)
    print("\n=== SUMMARY (Task 5) ===")
    print(f"generation.csv rows: {len(gen_out)}")
    print(f"generation_aggregates.csv rows: {len(gen_agg_out)}")
    print(f"capacity.csv rows: {len(cap_out)}")
    print(f"capacity_aggregates.csv rows: {len(cap_agg_out)}")
    print(f"emissions_intensity.csv rows: {len(emis_out)}")

    windows = {
        'Jan-Nov 2024': [f'2024-{m:02d}-01' for m in range(1, 12)],
        'Jan-Nov 2025': [f'2025-{m:02d}-01' for m in range(1, 12)]
    }

    for w_name, w_dates in windows.items():
        sub_solar = gen_out[(gen_out['date'].isin(w_dates)) & (gen_out['fuel'] == 'Solar')]
        null_solar = sub_solar[sub_solar['is_null']].groupby('state').size()
        print(f"Solar gen null states ({w_name}): {len(null_solar)}")
        
        sub_coal = gen_out[(gen_out['date'].isin(w_dates)) & (gen_out['fuel'] == 'Coal')]
        null_coal = sub_coal[sub_coal['is_null']].groupby('state').size()
        print(f"Coal gen null states ({w_name}): {len(null_coal)}")

        sub_tot = gen_agg_out[(gen_agg_out['date'].isin(w_dates)) & (gen_agg_out['aggregate'] == 'Total Generation')]
        null_tot = sub_tot[sub_tot['is_null']].groupby('state').size()
        print(f"Total gen null states ({w_name}): {len(null_tot)}")

        sub_scap = cap_out[(cap_out['date'].isin(w_dates)) & (cap_out['fuel'] == 'Solar')]
        null_scap = sub_scap[sub_scap['is_null']].groupby('state').size()
        print(f"Solar cap null states ({w_name}): {len(null_scap)}")

    for w_name, w_dates in windows.items():
        cov = gen_out[gen_out['date'].isin(w_dates)].groupby(['state', 'fuel'])['date'].nunique()
        print(f"Month coverage ({w_name}): min {cov.min()}, max {cov.max()} months (expected 11).")

if __name__ == "__main__":
    main()
