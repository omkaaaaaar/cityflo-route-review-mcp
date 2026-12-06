from __future__ import annotations

from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer

from .analysis import (
    get_route_summaries,
    get_trip_details as analysis_get_trip_details,
    get_worst_routes as analysis_get_worst_routes,
    load_and_analyze,
)

DATA_DIR = Path(__file__).resolve().parents[1] / "assignment" / "data"
TRIPS_CSV = DATA_DIR / "trips.csv"
SCHEDULE_CSV = DATA_DIR / "schedule_v2.csv"

mcp = MCPServer("cityflo-ops-review")


def _load() -> dict[str, Any]:
    return load_and_analyze(TRIPS_CSV, SCHEDULE_CSV)


@mcp.tool()
def get_route_summary() -> dict[str, Any]:
    """Return per-route metrics for all routes (valid trips only in aggregates).

    Applies agreed rules: normalize actual_arrival to IST using tz_offset; use
    schedule_v2 revised_runtime_min for matching routes on/after effective_date,
    else scheduled_runtime_min; exclude unparseable timestamps and negative
    actual runtimes from aggregates (excluded IDs/reasons tracked separately).
    Lateness = actual runtime - applicable scheduled runtime.
    """
    return get_route_summaries(_load())


@mcp.tool()
def get_worst_routes(top_n: int = 5) -> dict[str, Any]:
    """Return ranked worst routes and the final worst three.

    Ranking: % valid trips late by >5 min (desc), median lateness (desc), p90 (desc).
    Also returns R-35 severe-incident flag for Wednesday 2026-08-05 concentration.
    """
    data = _load()
    n = max(1, min(int(top_n), len(data["ranked_routes"])))
    return analysis_get_worst_routes(data, top_n=n)


@mcp.tool()
def get_trip_details(route: str, include_valid: bool = True, include_excluded: bool = True) -> dict[str, Any]:
    """Return trip-level evidence for a selected route.

    Includes per-trip normalized arrival (IST), applicable schedule/runtime rule,
    computed lateness, and exclusion reasons/IDs where applicable. Never exposes
    rider phone numbers or complaint text.
    """
    return analysis_get_trip_details(_load(), route=route, include_valid=include_valid, include_excluded=include_excluded)


if __name__ == "__main__":
    mcp.run()
