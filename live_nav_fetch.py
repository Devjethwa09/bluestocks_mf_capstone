from pathlib import Path
import pandas as pd
import requests

raw_dir = Path(__file__).resolve().parent / "data" / "raw"
raw_dir.mkdir(parents=True, exist_ok=True)

schemes = {
    125497: "hdfc_top_100_direct",
    119551: "sbi_bluechip",
    120503: "icici_bluechip",
    118632: "nippon_large_cap",
    119092: "axis_bluechip",
    120841: "kotak_bluechip",
}

for code, slug in schemes.items():
    url = f"https://api.mfapi.in/mf/{code}"
    resp = requests.get(url, timeout=20)
    resp.raise_for_status()
    payload = resp.json()

    df = pd.DataFrame(payload.get("data", []))
    df["amfi_code"] = code
    df["scheme_name"] = payload.get("meta", {}).get("scheme_name", "")

    out_path = raw_dir / f"live_nav_{code}_{slug}.csv"
    df.to_csv(out_path, index=False)
    print(f"Saved {len(df)} rows -> {out_path.name}")