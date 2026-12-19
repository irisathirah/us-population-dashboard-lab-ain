"""Reusable calculations for a US population dashboard."""
from __future__ import annotations
import pandas as pd

REQUIRED = {"states", "states_code", "year", "population"}


def clean_population_data(raw: pd.DataFrame) -> pd.DataFrame:
    """Validate, tidy, and order a Census-style population table."""
    df = raw.loc[:, ~raw.columns.astype(str).str.startswith("Unnamed:")].copy()
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
    df = df[["states", "states_code", "year", "population"]].copy()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["population"] = pd.to_numeric(df["population"], errors="coerce")
    df = df.dropna(subset=["states", "states_code", "year", "population"])
    df = df[df["population"] >= 0]
    df["year"] = df["year"].astype(int)
    df["population"] = df["population"].astype(int)
    df["states"] = df["states"].astype(str).str.strip()
    df["states_code"] = df["states_code"].astype(str).str.strip()
    return df.drop_duplicates(["states_code", "year"]).sort_values(["year", "states"]).reset_index(drop=True)


def year_change(data: pd.DataFrame, year: int) -> pd.DataFrame:
    """Join jurisdictions by state code, never by incidental row order."""
    current = data[data.year == year].copy()
    prev = data[data.year == year - 1][["states_code", "population"]].rename(columns={"population": "previous_population"})
    changed = current.merge(prev, on="states_code", how="left", validate="one_to_one")
    changed["change"] = changed["population"] - changed["previous_population"]
    changed["change_pct"] = 100 * changed["change"] / changed["previous_population"].replace(0, float("nan"))
    return changed.sort_values("change", ascending=False, na_position="last").reset_index(drop=True)


def compact(n: int | float) -> str:
    sign = "−" if n < 0 else ""
    n = abs(n)
    if n >= 1_000_000:
        return f"{sign}{n / 1_000_000:,.2f}M"
    if n >= 1_000:
        return f"{sign}{n / 1_000:,.1f}K"
    return f"{sign}{n:,.0f}"
