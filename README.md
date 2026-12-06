# Cityflo Ops Review (MCP Server)

Small MCP server for Priya's Friday route-review question: which routes were actually late this week, by how much, and which three were worst.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Run (MCP server, stdio)

```bash
.venv/bin/python -m mcp_server.server
```

The server loads data from `assignment/data/trips.csv` and `assignment/data/schedule_v2.csv`.

## Tools

- `get_route_summary()` — per-route metrics for all routes (valid trips only in aggregates) plus exclusion counts.
- `get_worst_routes(top_n=5)` — ranked routes, final worst three, and R-35 severe-incident flag.
- `get_trip_details(route, include_valid=true, include_excluded=true)` — trip-level evidence for a route (normalized IST arrival, schedule rule used, lateness, exclusion reasons/IDs).

## Rules implemented

- Normalize `actual_arrival` to IST using `tz_offset` before runtime calculation.
- Lateness = `actual_runtime_min - applicable_scheduled_runtime_min`.
- For routes in `schedule_v2.csv`, use `revised_runtime_min` on/after `effective_date`; otherwise use export `scheduled_runtime_min`.
- Exclude unparseable timestamps/runtimes and negative actual runtimes (after IST normalization) from aggregates; keep excluded trip IDs/reasons.
- Ranking: `% valid trips late by > 5 min` desc, then `median lateness` desc, then `p90` desc.
- Privacy: no rider phone numbers or verbatim complaint text in outputs.

## Tests

```bash
.venv/bin/python -m unittest tests.test_analysis -v
```
