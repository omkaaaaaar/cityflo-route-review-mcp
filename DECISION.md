# DECISION — Friday Route Review (Mumbai North)

**Verdict owner:** Priya (Ops Lead)  
**Question:** Which routes were actually late this week, by how much, and which three were worst?  
**Data:** `assignment/data/trips.csv` (5,292 rows, R-01..R-40, 2026-08-03..2026-08-09), `assignment/data/schedule_v2.csv`, `assignment/data/ops_log.txt` (context only, not joined).

## Final verdict (worst three)
Ranked by **% valid trips late by >5 min** (desc), tie-break **median lateness** (desc), then **p90 lateness** (desc). Lateness = IST-normalized actual runtime − applicable scheduled runtime.

1. **R-33 — WORST #1 (Flag):** n=104 valid (1 excluded). **49/104 = 47.12% >5 min**, median **5.0 min**, p90 **10.0 min**, mean 5.36 min.
2. **R-27 — WORST #2 (Flag):** n=143 valid (4 excluded). **62/143 = 43.36% >5 min**, median **4.0 min**, p90 **14.0 min**, mean 4.14 min. (REC-114 schedule_v2 applied from 2026-08-05.)
3. **R-14 — WORST #3 (Flag):** n=118 valid (1 excluded). **51/118 = 43.22% >5 min**, median **4.0 min**, p90 **12.0 min**, mean 2.47 min. (REC-114 schedule_v2 applied from 2026-08-05.)

**Boundary sensitivity (quantified):** R-27 vs R-14 gap is **0.14 pp** (62/143 vs 51/118). The 0.14 percentage-point gap is smaller than either route’s one-trip percentage increment. One fewer late on R-27 (61/143 = 42.66%) would drop it below R-14; one more late on R-14 (52/118 = 44.07%) would move it above R-27. R-14 vs R-26 gap is **0.50 pp** (51/118 = 43.22% vs 44/103 = 42.72%); one more late on R-26 (45/103 = 43.69%) would push R-26 above R-14 and into the top three. The top-three is therefore stable in direction but thin at the R-14/R-26 boundary.

**R-35 — SEPARATE SEVERE-INCIDENT FLAG (not top-3 by rule):** rank #8, n=132 valid (1 excluded), **32/132 = 24.24% >5 min**, median **2.0 min**, p90 **49.8 min**, mean 8.05 min. Wednesday 2026-08-05 concentration: 19/19 valid trips >5 min, mean **+51.32 min**, median 52.0, max +61.0 (`T1-04521`); non-Wed 13/113 >5 min (11.5%), mean **+0.78 min**. Treat as incident-day concentration on 2026-08-05 (ops log notes waterlogging/festival that day, but no trip-level join/cause proof), not routine worst-route lateness.

## One verdict per route (valid trips only in aggregates)

| Route | Verdict | Rank | Valid n | Excl | % >5m | Median (min) | P90 (min) | Mean (min) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| R-01 | Clear | 34 | 153 | 1 | 8.50 | 1.0 | 5.0 | 0.82 |
| R-02 | Clear | 27 | 105 | 0 | 14.29 | 2.0 | 6.0 | 1.34 |
| R-03 | Watch | 17 | 103 | 2 | 20.39 | 2.0 | 7.0 | 1.70 |
| R-04 | Clear | 33 | 144 | 3 | 9.72 | 0.0 | 5.0 | 0.17 |
| R-05 | Watch | 18 | 105 | 0 | 19.05 | 2.0 | 7.0 | 2.34 |
| R-06 | Clear | 38 | 117 | 2 | 5.13 | -2.0 | 3.4 | -1.45 |
| R-07 | Watch | 11 | 147 | 0 | 21.77 | 3.0 | 7.4 | 2.73 |
| R-08 | Watch | 16 | 126 | 0 | 20.63 | 3.0 | 7.0 | 2.36 |
| R-09 | Watch | 9 | 146 | 1 | 22.60 | 2.0 | 7.5 | 2.31 |
| R-10 | Clear | 28 | 126 | 0 | 14.29 | 1.0 | 6.5 | 1.07 |
| R-11 | Watch | 20 | 137 | 3 | 16.79 | 2.0 | 7.4 | 2.26 |
| R-12 | Clear | 29 | 112 | 0 | 13.39 | 2.0 | 6.0 | 1.79 |
| R-13 | Clear | 37 | 133 | 0 | 6.02 | -1.0 | 4.8 | -0.93 |
| R-14 | **Late (Worst #3)** | 3 | 118 | 1 | 43.22 | 4.0 | 12.0 | 2.47 |
| R-15 | Watch | 13 | 119 | 0 | 21.01 | 3.0 | 8.0 | 2.67 |
| R-16 | Clear | 39 | 146 | 1 | 4.79 | 0.0 | 4.0 | -0.19 |
| R-17 | Watch | 7 | 147 | 0 | 27.89 | 3.0 | 8.0 | 2.98 |
| R-18 | Watch | 15 | 154 | 0 | 20.78 | 2.0 | 7.0 | 2.03 |
| R-19 | Watch | 19 | 125 | 1 | 18.40 | 3.0 | 7.0 | 2.33 |
| R-20 | Watch | 21 | 145 | 2 | 16.55 | 2.0 | 6.6 | 1.97 |
| R-21 | Watch | 14 | 124 | 2 | 20.97 | 2.0 | 7.0 | 1.82 |
| R-22 | Watch | 24 | 112 | 0 | 16.07 | 2.0 | 6.0 | 1.82 |
| R-23 | Clear | 36 | 132 | 1 | 6.06 | 0.0 | 5.0 | 0.11 |
| R-24 | Clear | 30 | 146 | 1 | 10.96 | 1.0 | 6.0 | 0.84 |
| R-25 | Clear | 26 | 139 | 1 | 14.39 | 1.0 | 7.0 | 1.45 |
| R-26 | Late (near-worst) | 4 | 103 | 2 | 42.72 | 4.0 | 9.0 | 4.51 |
| R-27 | **Late (Worst #2)** | 2 | 143 | 4 | 43.36 | 4.0 | 14.0 | 4.14 |
| R-28 | Clear | 31 | 151 | 3 | 9.93 | 1.0 | 5.0 | 0.62 |
| R-29 | Clear | 40 | 151 | 3 | 3.97 | -1.0 | 4.0 | -0.93 |
| R-30 | Clear | 35 | 147 | 0 | 7.48 | -1.0 | 5.0 | -0.38 |
| R-31 | Watch (borderline) | 6 | 112 | 0 | 33.04 | 4.0 | 8.0 | 3.59 |
| R-32 | Clear | 25 | 133 | 0 | 15.79 | 1.0 | 7.0 | 1.17 |
| R-33 | **Late (Worst #1)** | 1 | 104 | 1 | 47.12 | 5.0 | 10.0 | 5.36 |
| R-34 | Watch | 10 | 124 | 2 | 22.58 | 3.0 | 8.0 | 2.51 |
| R-35 | **Severe incident flag (not routine worst-3)** | 8 | 132 | 1 | 24.24 | 2.0 | 49.8 | 8.05 |
| R-36 | Clear | 32 | 132 | 1 | 9.85 | 1.0 | 5.0 | 0.22 |
| R-37 | Late (near-worst) | 5 | 105 | 0 | 40.00 | 4.0 | 9.0 | 4.13 |
| R-38 | Watch | 22 | 146 | 1 | 16.44 | 1.0 | 7.0 | 1.49 |
| R-39 | Watch | 23 | 154 | 0 | 16.23 | 2.0 | 6.0 | 1.81 |
| R-40 | Watch | 12 | 152 | 2 | 21.71 | 3.0 | 7.0 | 2.61 |

*Verdict bands (explicit, rerunnable):* **Late (action band)** = ranks 1–5 by the ranking rule above (R-33,R-27,R-14,R-26,R-37). **Watch** = ranks 6–24. **Clear** = ranks 25–40. **Exception:** R-35 (rank #8 by rule) is labeled **Severe incident flag** (incident-day concentration) instead of Watch; see Decision 1/5.

## Consequential decisions (rerunnable)

### 1) Lateness definition and ranking rule
- **Rule:** Normalize `actual_arrival` to IST as `actual_arrival_ist = actual_arrival - tz_offset + 05:30`. Compute `actual_runtime_min = actual_arrival_ist - scheduled_departure_local`. Compute `lateness_min = actual_runtime_min - applicable_scheduled_runtime_min`. A trip is “late (>5 min)” when `lateness_min > 5`. Rank routes by `% valid trips >5 min` desc, tie-break `median lateness_min` desc, then `p90 lateness_min` desc.
- **Case it breaks on:** **R-35** (`T1-04521`, 2026-08-05, sched 35, actual 96, +61 min; 2026-08-05 mean +51.32 min, 19/19 >5 min) ranks #8 by this rule (24.24% >5, median 2.0) but would rank #1 by mean (8.05). I keep the rule because it measures routine rider pain frequency, not a one-day concentration.
- **Cost, and who pays:** Flagging R-35 as worst-3 would punish R-35 depot/ops for a concentrated Wed incident (19 trips) while diluting routine failures on R-33 (49/104 trips >5 min). Clearing R-35 entirely would ignore riders hit by +36..+61 min delays on 2026-08-05 (refund/complaint risk). I split the difference: no worst-3 label, but a mandatory severe-incident flag.
- **What would change my mind:** If Wed 2026-08-05 is confirmed corridor-specific for R-35 only and recurrence probability is high (or if >5-min late share stays >35% on non-Wed days), promote R-35 into worst-3.

### 2) IST normalization (tz_offset)
- **Rule:** Always convert arrival to IST before runtime. Do not drop rows solely because `tz_offset` is not +05:30; drop only if timestamp/runtime is invalid or runtime becomes negative after normalization.
- **Case it breaks on:** **T1-02864 (R-23, 2026-08-03 06:14, actual 01:32, tz +00:00, sched 50)** is -332 min late naively but **-2 min** after IST normalization (arrival 07:02 IST, runtime 48). Keeping it as invalid would make R-23 look worse.
- **Cost, and who pays:** Wrongly excluding/penalizing UTC-stamped trips inflates lateness and can falsely flag routes (depot head loses incentive; Priya loses credibility). Wrongly trusting raw offsets without normalization would also corrupt runtimes.
- **What would change my mind:** Device audit proving `+00:00` rows had local-clock timestamps (not UTC) would make T1-02864 invalid; no such evidence in data.

### 3) Invalid rows excluded from aggregates (but kept as evidence)
- **Rule:** Exclude from aggregates rows with unparseable timestamps/runtimes (e.g., `08:60`) or negative actual runtime after IST normalization. Keep excluded trip IDs + reasons in tool output.
- **Case it breaks on:** **T1-01691 (R-14, 2026-08-04 08:55 sched, 08:50 actual, +05:30, sched 40)** and **T1-03491 (R-27, 2026-08-07 12:04->11:59, +05:30, sched 40)** are impossible (-5 min runtime). Excluding them removes 1 record from each route.
- **Cost, and who pays:** Including them would artificially improve means (fake “early” arrivals), letting lateness be understated and pushing refund/rating cost to riders. Excluding them slightly reduces sample (R-27 has 4 exclusions total: `T1-03396/T1-03414/T1-03490` `08:60`, `T1-03491` negative runtime; lowest usable coverage is R-27 97.3%). I keep exclusion and expose IDs.
- **What would change my mind:** A verified clock-correction log mapping these exact IDs to corrected timestamps.

### 4) REC-114 schedule_v2 application
- **Rule:** For routes present in `schedule_v2.csv`, use `revised_runtime_min` when `scheduled_departure` date >= `effective_date`; otherwise use export `scheduled_runtime_min`. For routes not in schedule_v2, use export runtime. Record schedule source per trip.
- **Case it breaks on:** **R-14** (schedule_v2: 53 min from 2026-08-05, note “reconciliation per REC-114”) — post-effective trips move from mean +7.93/+8.0 median (export) to +0.16/+0.0 (revised). **R-27** (45 min from 2026-08-05, note “no change”) becomes worse post-effective (mean +4.32/+6.0 median vs +2.25/+2.0 on export) and lands worst-2.
- **Cost, and who pays:** Not applying REC-114 would overstate R-14 lateness (depot head penalized unfairly; Priya’s numbers won’t match review). Applying R-27 v2 as written increases R-27 lateness exposure (depot head pays), but matches the supplied schedule_v2 table as given.
- **What would change my mind:** If Ops confirms “no change” for R-27 means “ignore v2 row/use export”, re-run R-27 with export runtime; if REC-114 effective_date is meant to apply pre-2026-08-05 too, re-run with all-week revised runtime.

### 5) Wednesday incident handling (ops log not joined)
- **Rule:** Do not join `ops_log.txt` to trips. Use it only as context; quantify 2026-08-05 (Wed) as a sensitivity slice in evidence. Keep Wed trips in aggregates (they happened to riders).
- **Case it breaks on:** **R-35 on 2026-08-05** (ops log notes waterlogging/diversion AM and festival surge PM that day; not trip-joined, not causal proof) accounts for 975 of 1,063 total lateness-minutes; excluding Wed would drop R-35 mean from 8.05 to 0.78.
- **Cost, and who pays:** Excluding Wed would hide real rider delay (refund/ratings cost). Fully blaming all Wed delays on weather would erase operator accountability where routes still performed badly on other days (R-33/R-27/R-26 remain bad excluding Wed).
- **What would change my mind:** Trip-level incident/cancellation tags or GPS route traces proving specific trips were force-majeure diversions.

## Evidence pointers (MCP tool)
- `get_worst_routes(top_n=5)` — final ranking + R-35 flag.
- `get_route_summary()` — one-row-per-route metrics.
- `get_trip_details(route="R-35")` — Wed incident trip IDs (`T1-04521`, etc.) and exclusion `T1-04540`.
- `get_trip_details(route="R-27")` / `R-14` / `R-23` — REC-114/exclusion/T1-02864 normalization evidence. 

**Privacy:** No rider phone numbers or verbatim complaint text are emitted by tools or this report; ops log is referenced by date/category only.