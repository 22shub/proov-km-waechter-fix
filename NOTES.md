# What I checked, and what the agent got wrong

DRAFT written by the agent from this session's actual work. Rewrite it in your own words before handing in.

## What the agent got wrong
- It first wrote `analyze.py` with a call that silently failed (a missing path argument). The run afterwards still printed the old stub output, and only that output showed the file had not changed. It had to write the file again.
- After the wear fix, the report still printed the average with `%d`, which would have cut 59.67 down to 59 again. The test only looked at the returned number, so it would not have caught this. It was changed to one decimal place.
- Deciding what a car with no reading means for the average is a judgement call that no test asked for. The agent chose to leave such cars out of the average, and said so. That choice should be confirmed by a person.
- The agent's first helper sweep only listed the miles problem; the value was not changed until it was approved.

## What I checked before I accepted its work
- Ran pytest before any change: 3 failed. After each single fix I ran it again, so each bug was tied to one test.
- New tests were run BEFORE the fix and failed for the expected reason (KeyError, and an average of 59 instead of 59.67), then passed after it.
- The 80% rule is tested at the exact boundary: 12,000 km is flagged, 11,999 km is not. A test also pins 15000 and 80, and `verify.py` confirms `settings.cfg` still says 15000 and 80.
- The miles factor was 1.609, which is km per mile. 100 km gave 160.9 miles; it now gives 62.1, with its own test.
- `git diff` shows only the intended lines changed.

## What the data actually said
- Total mileage and age do not predict breakdowns. Broken and healthy cars average 53,448 vs 53,302 km and 5.89 vs 5.88 years, with a correlation of about 0.
- The factors that do separate them: km since last service (correlation 0.40, strongest), average daily km (0.25) and load factor (0.22).
- The risk score weights those three by how well each separates the groups. The top quarter of cars by score had 53% breakdowns, against 22% for the whole fleet.
- Four rows in `fleet_history.csv` have more km since service than total odometer km (VOS-1032, 1130, 1479, 1633). They look like data errors and were left in, unchanged.
