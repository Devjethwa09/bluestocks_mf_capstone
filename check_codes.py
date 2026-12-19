import pandas as pd

master = pd.read_csv("data/raw/01_fund_master.csv")
nav = pd.read_csv("data/raw/02_nav_history.csv")

print("Fund Houses:", master["fund_house"].unique())
print("Categories:", master["category"].unique())
print("Sub-categories:", master["sub_category"].unique())
print("Risk Grades:", master["risk_category"].unique())

master_codes = set(master["amfi_code"].astype(str))
nav_codes = set(nav["amfi_code"].astype(str))

missing = master_codes - nav_codes
print("Missing codes in nav_history:", missing)

dupes = nav.duplicated().sum()
nulls = nav["nav"].isnull().sum()

summary = (
    f"Master codes: {len(master_codes)}\n"
    f"NAV codes: {len(nav_codes)}\n"
    f"Missing: {missing}\n"
    f"Duplicates: {dupes}\n"
    f"Null NAVs: {nulls}\n"
)
print(summary)

