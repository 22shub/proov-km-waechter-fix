# analyze.py
# SUMMARY: Breakdowns follow km since the last service (strongest), then daily driving and load.
# Total mileage and car age do NOT matter here: broken and healthy cars average the same of both.
#
# Run:  python analyze.py
# The 80% rule only warns once a car is nearly worn. This ranks cars by breakdown risk (0-100)
# so the fleet team can fix the risky ones first.

import pandas as pd

HISTORY_FILE = "fleet_history.csv"
FACTORS = ["km_since_service", "avg_daily_km", "load_factor"]   # columns that separate the groups
IGNORED = ["odometer_km", "age_years"]                          # columns that look obvious but do not


def compare_groups(df: pd.DataFrame) -> pd.DataFrame:
    """Return each column's mean for healthy vs broken-down cars, plus its correlation."""
    columns = FACTORS + IGNORED
    means = df.groupby("broke_down")[columns].mean().T
    means.columns = ["healthy_mean", "broke_down_mean"]
    means["correlation"] = df[columns].corrwith(df["broke_down"])
    return means.round(3)


def risk_scores(df: pd.DataFrame) -> pd.Series:
    """Score each car 0-100: factors are scaled to 0-1 and weighted by how well they separate."""
    correlation = df[FACTORS].corrwith(df["broke_down"]).clip(lower=0)
    weights = correlation / correlation.sum()
    scaled = (df[FACTORS] - df[FACTORS].min()) / (df[FACTORS].max() - df[FACTORS].min())
    return ((scaled * weights).sum(axis=1) * 100).round(1)


def main() -> None:
    df = pd.read_csv(HISTORY_FILE)
    print("Healthy vs broken-down cars (does the column separate them?):")
    print(compare_groups(df).to_string())

    df["risk"] = risk_scores(df)
    ranked = df.sort_values("risk", ascending=False)
    print("\nCars ranked by breakdown risk, highest first:")
    print(ranked[["car_id", "risk", "km_since_service", "avg_daily_km", "load_factor", "broke_down"]]
          .to_string(index=False))

    top = ranked.head(len(ranked) // 4)
    print(f"\nTop quarter by risk: {top['broke_down'].mean():.0%} broke down, "
          f"fleet average {df['broke_down'].mean():.0%}")


if __name__ == "__main__":
    main()
