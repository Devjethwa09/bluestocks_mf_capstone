from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"


def _normalize(series: pd.Series, higher_is_better: bool = True) -> pd.Series:
    s = pd.to_numeric(series, errors="coerce").fillna(series.median() if series.notna().any() else 0)
    rng = s.max() - s.min()
    if rng == 0:
        return pd.Series(0.5, index=s.index)
    norm = (s - s.min()) / rng
    return norm if higher_is_better else (1.0 - norm)


def load_fund_data(db_path: Path = DB_PATH) -> pd.DataFrame:
    with sqlite3.connect(db_path) as conn:
        query = """
        SELECT
            m.amfi_code,
            m.scheme_name,
            m.fund_house,
            m.category,
            m.sub_category,
            m.risk_category,
            p.aum_crore,
            p.alpha,
            p.beta,
            p.sharpe_ratio,
            p.sortino_ratio,
            p.expense_ratio_pct,
            p.benchmark_3yr_pct,
            p.return_3yr_pct
        FROM "01_fund_master" m
        LEFT JOIN "07_scheme_performance" p
            ON m.amfi_code = p.amfi_code
        """
        return pd.read_sql_query(query, conn)


def recommend_funds(
    risk_profile: str = "Moderate",
    category: str | None = None,
    top_n: int = 5,
    db_path: Path = DB_PATH,
) -> pd.DataFrame:
    """
    Recommend top mutual funds based on risk profile and optional category.
    risk_profile: 'Conservative' | 'Moderate' | 'Aggressive'
    """
    df = load_fund_data(db_path).copy()
    if df.empty:
        return df

    if category:
        df = df[df["category"].str.lower() == category.lower()].copy()

    # Weights tailored by investor risk profile
    weights_map = {
        "conservative": {"sharpe": 0.30, "alpha": 0.15, "expense": 0.30, "beta": 0.25},
        "moderate":     {"sharpe": 0.35, "alpha": 0.25, "expense": 0.20, "beta": 0.20},
        "aggressive":   {"sharpe": 0.25, "alpha": 0.45, "expense": 0.15, "beta": 0.15},
    }
    w = weights_map.get(risk_profile.strip().lower(), weights_map["moderate"])

    df["norm_sharpe"] = _normalize(df["sharpe_ratio"], higher_is_better=True)
    df["norm_alpha"] = _normalize(df["alpha"], higher_is_better=True)
    df["norm_expense"] = _normalize(df["expense_ratio_pct"], higher_is_better=False)
    df["norm_beta"] = _normalize(
        df["beta"],
        higher_is_better=(risk_profile.strip().lower() == "aggressive"),
    )

    df["composite_score"] = (
        w["sharpe"] * df["norm_sharpe"]
        + w["alpha"] * df["norm_alpha"]
        + w["expense"] * df["norm_expense"]
        + w["beta"] * df["norm_beta"]
    ).round(4)

    cols = [
        "amfi_code", "scheme_name", "fund_house", "category",
        "aum_crore", "alpha", "beta", "sharpe_ratio",
        "expense_ratio_pct", "composite_score",
    ]
    available = [c for c in cols if c in df.columns]
    return (
        df.sort_values("composite_score", ascending=False)[available]
        .head(top_n)
        .reset_index(drop=True)
    )


if __name__ == "__main__":
    print("\n--- Moderate Profile (Top 5) ---")
    print(recommend_funds("Moderate", top_n=5).to_string(index=False))