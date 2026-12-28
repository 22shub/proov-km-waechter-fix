# autopilot.py
# Fleet Autopilot: builds the morning message that tells the fleet team which cars to act on.
# It only BUILDS the message (a preview). Nothing is sent anywhere.
#
# Run:  python autopilot.py

import pandas as pd

from garage_radar import HISTORY_FILE, build_fleet, cars_hitting_line
from km_wachter import WARN_AT_PERCENT

COMPANY = "Vossberg Mobility (fictional)"


def build_digest(fleet: pd.DataFrame, days: int = 14, top: int = 5) -> dict:
    """Return the nightly message: a subject, a plain-text body and the cars it names."""
    due = fleet[fleet["due_now"]].head(top)
    upcoming = fleet[~fleet["due_now"] & fleet["days_to_flag"].between(1, days)].head(top)
    suspect = fleet[fleet["check_data"]]

    lines = [
        f"Good morning. {COMPANY} fleet digest.",
        "",
        f"{int(fleet['due_now'].sum())} cars are at the {WARN_AT_PERCENT}% service line now.",
        f"{cars_hitting_line(fleet, days)} more reach it within {days} days: book that many bays.",
        "",
        "Act today (highest breakdown risk first):",
    ]
    lines += [f"  - {car.car_id}: risk {car.risk:.0f}, wear {car.wear_percent:.0f}%" for car in due.itertuples()]
    lines += ["", f"Coming up within {days} days:"]
    lines += [f"  - {car.car_id}: in {int(car.days_to_flag)} days, risk {car.risk:.0f}" for car in upcoming.itertuples()]
    if len(suspect):
        lines += ["", f"Check the data of {len(suspect)} cars (km since service is larger than the odometer): "
                      + ", ".join(suspect["car_id"])]

    return {
        "subject": f"Fleet digest: {int(fleet['due_now'].sum())} cars due now",
        "body": "\n".join(lines),
        "cars": list(due["car_id"]) + list(upcoming["car_id"]),
    }


def main() -> None:
    digest = build_digest(build_fleet(pd.read_csv(HISTORY_FILE)))
    print(f"Subject: {digest['subject']}\n")
    print(digest["body"])


if __name__ == "__main__":
    main()
