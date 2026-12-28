# Garage Radar — pitch

**Built on KM-Wächter, a real fleet-service rule engine. Fictional company: Vossberg Mobility.**

## Who it is for
Fleet and workshop managers at rental, leasing, delivery and company-car fleets with hundreds to thousands of vehicles. Today they find out a car needs service only when it is nearly worn, or after it breaks down.

## What it does
- **Ranks every car by breakdown risk (0–100).** The score uses the factors that really separate broken-down cars in the history data: km since the last service, daily driving and load. Total mileage and age turned out not to matter, so the score ignores them.
- **Forecasts the day each car reaches the 80% service line**, so the workshop can book bays and parts ahead instead of reacting.
- **Flags suspect data instead of hiding it.** Cars whose km since service is larger than their odometer are marked "Check data", and their forecast is labelled an estimate.
- **Answers "what if?"** A slider shows how many more cars hit the line if the fleet is driven more.

## What it is worth to them
- **Fewer unplanned breakdowns.** An unplanned breakdown typically costs far more than a scheduled service (tow, replacement car, lost revenue). Fixing the riskiest cars first targets exactly those. In the sample data, the top quarter of cars by risk had 53% breakdowns against 22% for the whole fleet.
- **Better workshop planning.** "19 cars reach the line in 14 days, so book 19 bays" replaces last-minute scrambling.
- **Cleaner records.** Impossible odometer readings are caught automatically. This is a first step toward catching tampered or mistyped mileage.

*These are the value arguments, not measured savings. The sample data has 120 cars, and real savings need a pilot on a customer's own fleet.*

## How it is built
- Uses the repository's real rule code (`km_wachter.py`: 15,000 km interval, flag at 80%) and risk score (`analyze.py`). The page does not copy the rules.
- Python only, with pandas and a small built-in web server. No installs beyond pandas.
- 22 automated tests cover the rules, forecast, data check and server data.

## Honest limits
- The risk score comes from 120 cars and a simple correlation weighting. It is a ranking aid, not a proven predictor.
- The forecast assumes each car keeps its current daily driving.
- Four sample rows have impossible data and are estimates.

## Fleet Autopilot (preview included)
The page shows "tomorrow morning's message": the cars to act on today and in the next 14 days, plus a data-check warning. It only builds the text and sends nothing.

## Next upgrade
Send that message for real (email or chat) on a schedule. This needs a delivery service and credentials, so it is a decision for the customer.
