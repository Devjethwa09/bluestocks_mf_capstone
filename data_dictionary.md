# Bluestock Mutual Fund Analytics — Data Dictionary

## 1. Star Schema Tables (`sql/schema.sql`)

| Table | Column | Data Type | Constraint / Key | Business Definition | Source |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `dim_fund` | `amfi_code` | TEXT | PRIMARY KEY | Unique AMFI scheme identifier | `01_fund_master.csv` |
| `dim_fund` | `scheme_name` | TEXT | NOT NULL | Official mutual fund scheme name | `01_fund_master.csv` |
| `dim_fund` | `category` | TEXT | — | Broad mutual fund category (Equity, Debt, Hybrid, etc.) | `01_fund_master.csv` |
| `dim_date` | `date_id` | INTEGER | PRIMARY KEY | Surrogate date key (`YYYYMMDD`) | Derived |
| `dim_date` | `full_date` | TEXT | UNIQUE, NOT NULL | Calendar date (`YYYY-MM-DD`) | Derived |
| `dim_date` | `year` | INTEGER | — | Calendar year | Derived |
| `dim_date` | `month` | INTEGER | — | Calendar month (1–12) | Derived |
| `fact_nav` | `amfi_code` | TEXT | FOREIGN KEY → `dim_fund` | AMFI scheme identifier | `02_nav_history.csv` |
| `fact_nav` | `date_id` | INTEGER | FOREIGN KEY → `dim_date` | Date key for the NAV observation | Derived |
| `fact_nav` | `nav` | REAL | `CHECK (nav > 0)` | Net Asset Value per unit in INR; forward-filled for weekends/holidays | `02_nav_history.csv` |
| `fact_transactions` | `amfi_code` | TEXT | FOREIGN KEY → `dim_fund` | AMFI scheme identifier | `08_investor_transactions.csv` |
| `fact_transactions` | `date_id` | INTEGER | FOREIGN KEY → `dim_date` | Transaction date key | Derived |
| `fact_transactions` | `transaction_type` | TEXT | — | Standardized transaction type (`SIP`, `Lumpsum`, `Redemption`) | `08_investor_transactions.csv` |
| `fact_transactions` | `amount_inr` | REAL | `CHECK (amount_inr > 0)` | Transaction amount in INR | `08_investor_transactions.csv` |
| `fact_transactions` | `state` | TEXT | — | Investor state | `08_investor_transactions.csv` |
| `fact_transactions` | `kyc_status` | TEXT | — | Standardized investor KYC status | `08_investor_transactions.csv` |
| `fact_performance` | `amfi_code` | TEXT | FOREIGN KEY → `dim_fund` | AMFI scheme identifier | `07_scheme_performance.csv` |
| `fact_performance` | `return_1yr_pct` | REAL | — | Trailing 1-year scheme return (%) | `07_scheme_performance.csv` |
| `fact_performance` | `return_3yr_pct` | REAL | — | Trailing 3-year scheme return (%) | `07_scheme_performance.csv` |
| `fact_performance` | `expense_ratio_pct` | REAL | `CHECK (0.1–2.5)` | Annual Total Expense Ratio (%) | `07_scheme_performance.csv` |
| `fact_performance` | `sharpe_ratio` | REAL | — | Risk-adjusted return metric | `07_scheme_performance.csv` |
| `fact_aum` | `fund_house` | TEXT | — | Asset Management Company (AMC) name | `03_aum_by_fund_house.csv` |
| `fact_aum` | `aum_crore` | REAL | `CHECK (aum_crore >= 0)` | AMC-level Assets Under Management in INR crore | `03_aum_by_fund_house.csv` |

---

## 2. Cleaned CSV Datasets (`data/processed/` & SQLite Staging Tables)

| Table / CSV | Rows | Key Columns & Units | Cleaning & Validation Applied | Source |
| :--- | ---: | :--- | :--- | :--- |
| `01_fund_master` | 40 | `amfi_code`, `scheme_name`, `fund_house`, `category` | Exact duplicates removed | `data/raw/01_fund_master.csv` |
| `02_nav_history` | 64,320 | `amfi_code`, `date` (datetime), `nav` (INR) | Parsed dates, sorted by `amfi_code` + `date`, deduplicated, reindexed to daily calendar range with `ffill()`, filtered `nav > 0` | `data/raw/02_nav_history.csv` |
| `03_aum_by_fund_house` | 90 | `fund_house`, `aum_crore` (INR crore) | Exact duplicates removed | `data/raw/03_aum_by_fund_house.csv` |
| `04_monthly_sip_inflows` | 48 | Monthly SIP inflow series | Exact duplicates removed | `data/raw/04_monthly_sip_inflows.csv` |
| `05_category_inflows` | 144 | Category-level inflow series | Exact duplicates removed | `data/raw/05_category_inflows.csv` |
| `06_industry_folio_count` | 21 | Industry folio counts | Exact duplicates removed | `data/raw/06_industry_folio_count.csv` |
| `07_scheme_performance` | 40 | `amfi_code`, `return_1yr_pct`, `return_3yr_pct`, `return_5yr_pct`, `benchmark_3yr_pct`, `alpha`, `beta`, `sharpe_ratio`, `sortino_ratio`, `std_dev_ann_pct`, `max_drawdown_pct`, `aum_crore` (INR crore), `expense_ratio_pct` (%), `morningstar_rating`, `risk_grade`, `expense_ratio_flag` (BOOL) | Numeric coercion on return/risk/AUM/TER columns; flagged `expense_ratio_pct` outside `0.1%–2.5%` (0 flagged); deduplicated | `data/raw/07_scheme_performance.csv` |
| `08_investor_transactions` | 32,778 | `investor_id`, `transaction_date` (datetime), `amfi_code`, `transaction_type`, `amount_inr` (INR), `state`, `city`, `city_tier`, `age_group`, `gender`, `annual_income_lakh` (INR lakh), `payment_mode`, `kyc_status` | Parsed `transaction_date`, filtered `amount_inr > 0`, standardized `transaction_type` (`SIP`, `Lumpsum`, `Redemption`), title-cased `kyc_status`, deduplicated | `data/raw/08_investor_transactions.csv` |
| `09_portfolio_holdings` | 322 | Scheme portfolio holdings | Exact duplicates removed | `data/raw/09_portfolio_holdings.csv` |
| `10_benchmark_indices` | 8,050 | Benchmark index time series | Exact duplicates removed | `data/raw/10_benchmark_indices.csv` |