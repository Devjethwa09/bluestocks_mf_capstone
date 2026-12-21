from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine

root = Path(__file__).resolve().parents[1]
raw = root / "data" / "raw"
processed = root / "data" / "processed"
db_dir = root / "data" / "db"

processed.mkdir(parents=True, exist_ok=True)
db_dir.mkdir(parents=True, exist_ok=True)

files = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv",
]

nav = pd.read_csv(raw / "02_nav_history.csv")
nav["date"] = pd.to_datetime(nav["date"], errors="coerce")
nav["nav"] = pd.to_numeric(nav["nav"], errors="coerce")
nav = nav.dropna(subset=["amfi_code", "date", "nav"])
nav = nav.drop_duplicates(subset=["amfi_code", "date"])
nav = nav.sort_values(["amfi_code", "date"])

nav_parts = []
for code, df_code in nav.groupby("amfi_code"):
    dates = pd.date_range(df_code["date"].min(), df_code["date"].max(), freq="D")
    temp = df_code.set_index("date").reindex(dates)
    temp["amfi_code"] = code
    temp["nav"] = temp["nav"].ffill()
    temp = temp.reset_index().rename(columns={"index": "date"})
    nav_parts.append(temp)

nav_clean = pd.concat(nav_parts, ignore_index=True)
nav_clean = nav_clean[nav_clean["nav"] > 0]
nav_clean.to_csv(processed / "02_nav_history.csv", index=False)


txn = pd.read_csv(raw / "08_investor_transactions.csv")
txn["transaction_date"] = pd.to_datetime(txn["transaction_date"], errors="coerce")
txn["amount_inr"] = pd.to_numeric(txn["amount_inr"], errors="coerce")
txn = txn[txn["amount_inr"] > 0]
txn["transaction_type"] = (
    txn["transaction_type"]
    .astype(str)
    .str.strip()
    .str.title()
    .replace({"Sip": "SIP", "Lump Sum": "Lumpsum", "Redeem": "Redemption"})
)
txn["kyc_status"] = txn["kyc_status"].astype(str).str.strip().str.title()
txn = txn.drop_duplicates()
txn.to_csv(processed / "08_investor_transactions.csv", index=False)

perf = pd.read_csv(raw / "07_scheme_performance.csv")
numeric_cols = [
    "return_1yr_pct",
    "return_3yr_pct",
    "return_5yr_pct",
    "benchmark_3yr_pct",
    "alpha",
    "beta",
    "sharpe_ratio",
    "sortino_ratio",
    "std_dev_ann_pct",
    "max_drawdown_pct",
    "aum_crore",
    "expense_ratio_pct",
]
for col in numeric_cols:
    if col in perf.columns:
        perf[col] = pd.to_numeric(perf[col], errors="coerce")

perf["expense_ratio_flag"] = (perf["expense_ratio_pct"] < 0.1) | (perf["expense_ratio_pct"] > 2.5)
print("Out-of-range expense ratios:", perf["expense_ratio_flag"].sum())
perf = perf.drop_duplicates()
perf.to_csv(processed / "07_scheme_performance.csv", index=False)

done = {"02_nav_history.csv", "07_scheme_performance.csv", "08_investor_transactions.csv"}
for name in files:
    if name not in done:
        df = pd.read_csv(raw / name).drop_duplicates()
        df.to_csv(processed / name, index=False)

engine = create_engine(f"sqlite:///{db_dir / 'bluestock_mf.db'}")
for name in files:
    table = name.replace(".csv", "")
    df = pd.read_csv(processed / name)
    df.to_sql(table, engine, if_exists="replace", index=False)
    db_rows = pd.read_sql(f'SELECT COUNT(*) AS n FROM "{table}"', engine)["n"].iloc[0]
    print(f"{table}: CSV={len(df)}, DB={db_rows}")