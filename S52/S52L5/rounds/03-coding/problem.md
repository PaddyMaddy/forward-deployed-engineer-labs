# Mock round 3: coding (45 minutes)

Two teams publish maintenance windows for a service as [start, end) minute ranges within a day (0-1440).
1. Merge overlapping or touching windows.
2. Return the free slots of at least `need` minutes between `day_start` and `day_end`, earliest first.
Used for: finding a slot for a canary deployment when neither team is in maintenance.
Talk through complexity and edge cases (empty input, nested windows, windows outside the day).
