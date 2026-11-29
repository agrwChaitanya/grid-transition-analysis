"""
scripts/05_diagnostics.py
Read-only diagnostics script.
"""
import pandas as pd

def main():
    gen = pd.read_csv('data/clean/generation.csv')
    print('1. Rows per year:\n', gen.groupby('year').size())
    state_counts = gen.groupby('state').size()
    modal_count = state_counts.mode()[0]
    anomalous = state_counts[state_counts != modal_count]
    print('States with row count different from mode:', anomalous.to_dict())
    
    all_states = gen['state'].unique()
    all_months = pd.date_range(start='2019-01-01', end='2025-11-01', freq='MS').strftime('%Y-%m-%d').tolist()
    grid = pd.MultiIndex.from_product([all_states, all_months], names=['state', 'date']).to_frame(index=False)
    valid_grid = grid[~((grid['state'] == 'Ladakh') & (grid['date'] < '2021-07-01'))]
    absent = set(zip(valid_grid['state'], valid_grid['date'])) - set(zip(gen['state'], gen['date']))
    print('Absent pairs count:', len(absent))
    print('Nulls dropped: False (is_null flag used instead).')

    print('2. India Total name: \"India Total\" (State type == total). Others name: \"Others\" (State == Others).')

    cap = pd.read_csv('data/clean/capacity.csv')
    sol25 = cap[(cap['year'] == 2025) & (cap['fuel'] == 'Solar')]
    for st in ['Chandigarh', 'Dadra and Nagar Haveli and Daman and Diu']:
        nulls = sol25[(sol25['state'] == st) & (sol25['is_null'])]['date'].tolist()
        print(f'3. {st} null months in 2025:', nulls)

    raw_m = pd.read_csv('data/raw/india_monthly_full_release_long_format.csv')
    c_solar = raw_m[(raw_m['Category']=='Capacity') & (raw_m['Variable']=='Solar') & (raw_m['Unit']=='MW') & (raw_m['Date'] >= '2024-01-01')]
    s36 = (c_solar['State type'].isin(['state', 'Union territory'])) & (c_solar['State'] != 'Others')
    print('4. Solar capacity gaps > 1 MW (Jan 2024 - Nov 2025):')
    for dt in sorted(c_solar['Date'].unique()):
        sub = c_solar[c_solar['Date'] == dt]
        s36_sum = sub.loc[s36, 'Value'].sum()
        oth = sub.loc[sub['State']=='Others', 'Value']
        oth_val = oth.values[0] if len(oth) > 0 and not pd.isna(oth.values[0]) else 'NULL'
        ind = sub.loc[sub['State type']=='total', 'Value']
        ind_val = ind.values[0] if len(ind) > 0 and not pd.isna(ind.values[0]) else 'NULL'
        if isinstance(ind_val, (int, float)) and isinstance(s36_sum, (int, float)):
            gap = ind_val - s36_sum
            if gap > 1.0:
                print(f'{dt}: India={ind_val}, 36Sum={s36_sum:.2f}, Gap={gap:.2f}, Others={oth_val}')

if __name__ == '__main__':
    main()
