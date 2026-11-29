# India grid transition project (portfolio, beginner-explainable)
Rules:
- Never edit data/raw. Never assume column names; inspect first.
- Write code to scripts/ as numbered files. Print summaries only, under 50 lines.
- Never invent or round figures. Never fill nulls with zero. Print every filter with its row count.
- Comment code in plain English. Append each assumption to DECISIONS.md as one line.
- Do one stage, then stop and wait.
Data facts:
- Monthly file Jan 2019 to Nov 2025; yearly file 2019-2024 (reconciliation only).
- 38 State rows = 36 real states/UTs + India total + "Others". Analyse the 36 only.
- Sum only: Bioenergy, Coal, Gas, Hydro, Nuclear, Other Fossil, Other Renewables,
  Solar, Wind. Total/Fossil/Clean are aggregates: cross-checks only. Unit % rows: never sum.
- Main comparison: Jan-Nov 2025 vs Jan-Nov 2024. Label outputs "Jan-Nov 2025".
- Ladakh starts 2021-07 (before that inside J&K).