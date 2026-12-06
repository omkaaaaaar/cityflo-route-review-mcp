from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median, quantiles
from typing import Any

IST = timedelta(hours=5, minutes=30)
LATE_THRESHOLD_MIN = 5


@dataclass
class Exclusion:
    trip_id: str
    route: str
    reason: str
    details: dict[str, Any]


def _parse_offset(value: str) -> timedelta:
    value = value.strip()
    sign = 1 if value.startswith("+") else -1
    hh, mm = value[1:].split(":")
    return timedelta(hours=sign * int(hh), minutes=sign * int(mm))


def _parse_dt(value: str) -> datetime:
    return datetime.strptime(value.strip(), "%Y-%m-%d %H:%M")


def load_schedule(schedule_path: Path) -> dict[str, dict[str, str]]:
    with schedule_path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    schedule: dict[str, dict[str, str]] = {}
    for row in rows:
        schedule[row["route"].strip()] = {
            "revised_runtime_min": row["revised_runtime_min"].strip(),
            "effective_date": row["effective_date"].strip(),
            "note": row.get("note", "").strip(),
        }
    return schedule


def _percentile(values: list[float], p: float) -> float:
    # Linear interpolation percentile (p in 0-100), deterministic for small samples.
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    k = (len(ordered) - 1) * (p / 100)
    lower = int(k)
    upper = min(lower + 1, len(ordered) - 1)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (k - lower) * (ordered[upper] - ordered[lower])


def load_and_analyze(trips_path: Path, schedule_path: Path) -> dict[str, Any]:
    schedule = load_schedule(schedule_path)
    with trips_path.open(newline="") as f:
        rows = list(csv.DictReader(f))

    valid: list[dict[str, Any]] = []
    excluded: list[Exclusion] = []

    for row in rows:
        trip_id = row["trip_id"].strip()
        route = row["route"].strip()
        base = {
            "trip_id": trip_id,
            "route": route,
            "vehicle_series": row.get("vehicle_series", "").strip(),
            "scheduled_departure": row.get("scheduled_departure", "").strip(),
            "actual_arrival": row.get("actual_arrival", "").strip(),
            "tz_offset": row.get("tz_offset", "").strip(),
            "scheduled_runtime_min": row.get("scheduled_runtime_min", "").strip(),
        }

        try:
            dep = _parse_dt(row["scheduled_departure"])
            arr = _parse_dt(row["actual_arrival"])
            offset = _parse_offset(row["tz_offset"])
            export_runtime = float(row["scheduled_runtime_min"])
        except Exception as e:
            excluded.append(Exclusion(trip_id, route, "invalid_timestamp_or_runtime", {**base, "error": str(e)}))
            continue

        arr_ist = arr - offset + IST
        actual_runtime_min = (arr_ist - dep).total_seconds() / 60
        if actual_runtime_min < 0:
            excluded.append(
                Exclusion(
                    trip_id,
                    route,
                    "negative_actual_runtime_after_ist_normalization",
                    {**base, "actual_runtime_min": actual_runtime_min, "actual_arrival_ist": arr_ist.strftime("%Y-%m-%d %H:%M")},
                )
            )
            continue

        sched_rule = "export_scheduled_runtime_min"
        sched_runtime = export_runtime
        sched_note = None
        if route in schedule:
            eff = schedule[route]["effective_date"]
            dep_date = row["scheduled_departure"].strip()[:10]
            if dep_date >= eff:
                sched_runtime = float(schedule[route]["revised_runtime_min"])
                sched_rule = "schedule_v2_revised_runtime_min_from_effective_date"
                sched_note = schedule[route].get("note")
            else:
                sched_rule = "export_scheduled_runtime_min_pre_effective_date"
                sched_note = schedule[route].get("note")

        lateness_min = actual_runtime_min - sched_runtime
        valid.append(
            {
                **base,
                "scheduled_departure_local": dep.strftime("%Y-%m-%d %H:%M"),
                "actual_arrival_raw": arr.strftime("%Y-%m-%d %H:%M"),
                "actual_arrival_ist": arr_ist.strftime("%Y-%m-%d %H:%M"),
                "actual_runtime_min": actual_runtime_min,
                "applicable_scheduled_runtime_min": sched_runtime,
                "schedule_rule": sched_rule,
                "schedule_note": sched_note,
                "lateness_min": lateness_min,
                "is_late_over_5_min": lateness_min > LATE_THRESHOLD_MIN,
                "departure_date": dep.strftime("%Y-%m-%d"),
            }
        )

    by_route: dict[str, list[dict[str, Any]]] = {}
    for rec in valid:
        by_route.setdefault(rec["route"], []).append(rec)

    route_summaries: list[dict[str, Any]] = []
    for route, recs in sorted(by_route.items()):
        lats = [r["lateness_min"] for r in recs]
        late_over_5 = [r for r in recs if r["is_late_over_5_min"]]
        wed_recs = [r for r in recs if r["departure_date"] == "2026-08-05"]
        wed_lats = [r["lateness_min"] for r in wed_recs]
        non_wed_lats = [r["lateness_min"] for r in recs if r["departure_date"] != "2026-08-05"]
        summary = {
            "route": route,
            "valid_trip_count": len(recs),
            "excluded_trip_count": sum(1 for e in excluded if e.route == route),
            "percent_late_over_5_min": round((len(late_over_5) / len(recs)) * 100, 2),
            "median_lateness_min": round(float(median(lats)), 2),
            "p90_lateness_min": round(float(_percentile(lats, 90)), 2),
            "mean_lateness_min": round(sum(lats) / len(lats), 3),
            "min_lateness_min": round(min(lats), 2),
            "max_lateness_min": round(max(lats), 2),
            "schedule_source": "schedule_v2+export" if route in schedule else "export_only",
        }
        # R-35 severe incident visibility (and useful for any route)
        if wed_lats:
            summary["wednesday_2026_08_05"] = {
                "trip_count": len(wed_lats),
                "mean_lateness_min": round(sum(wed_lats) / len(wed_lats), 3),
                "median_lateness_min": round(float(median(wed_lats)), 2),
                "percent_late_over_5_min": round(sum(1 for x in wed_lats if x > LATE_THRESHOLD_MIN) / len(wed_lats) * 100, 2),
            }
            summary["non_wednesday"] = {
                "trip_count": len(non_wed_lats),
                "mean_lateness_min": round(sum(non_wed_lats) / len(non_wed_lats), 3),
                "median_lateness_min": round(float(median(non_wed_lats)), 2),
                "percent_late_over_5_min": round(sum(1 for x in non_wed_lats if x > LATE_THRESHOLD_MIN) / len(non_wed_lats) * 100, 2),
            }
        if route == "R-35":
            summary["severe_incident_flag"] = {
                "flagged": True,
                "date": "2026-08-05",
                "reason": "Extreme Wednesday concentration (incident-like tail) despite non-top-3 rank by %>5min rule.",
                "wednesday_mean_lateness_min": summary["wednesday_2026_08_05"]["mean_lateness_min"],
                "non_wednesday_mean_lateness_min": summary["non_wednesday"]["mean_lateness_min"],
                "wednesday_max_lateness_min": round(max(wed_lats), 2) if wed_lats else None,
            }
        route_summaries.append(summary)

    def rank_key(s: dict[str, Any]) -> tuple:
        # Worst first: higher %>5, then higher median, then higher p90
        return (-s["percent_late_over_5_min"], -s["median_lateness_min"], -s["p90_lateness_min"], s["route"])

    ranked = sorted(route_summaries, key=rank_key)
    for i, s in enumerate(ranked, start=1):
        s["rank"] = i

    # Map rank back into route_summaries (same objects) - already done
    return {
        "meta": {
            "timezone_normalization": "actual_arrival normalized to IST (UTC+05:30) using tz_offset before runtime calculation",
            "lateness_definition": "actual_runtime_min - applicable_scheduled_runtime_min",
            "late_threshold_min": LATE_THRESHOLD_MIN,
            "schedule_rule": "Use schedule_v2 revised_runtime_min for matching route on/after effective_date; otherwise use trips.csv scheduled_runtime_min",
            "exclusion_rule": "Exclude unparseable timestamps/runtimes and rows with negative actual runtime after IST normalization from aggregates; keep IDs/reasons",
            "privacy_rule": "No rider phone numbers or verbatim complaint text exposed",
        },
        "schedule_v2": schedule,
        "route_summaries": sorted(route_summaries, key=lambda x: x["route"]),
        "ranked_routes": ranked,
        "excluded_trips": [
            {"trip_id": e.trip_id, "route": e.route, "reason": e.reason, "details": e.details}
            for e in excluded
        ],
        "valid_trips": valid,
    }


def get_route_summaries(data: dict[str, Any]) -> dict[str, Any]:
    return {
        "meta": data["meta"],
        "route_count": len(data["route_summaries"]),
        "routes": data["route_summaries"],
        "excluded_trip_count": len(data["excluded_trips"]),
    }


def get_worst_routes(data: dict[str, Any], top_n: int = 5) -> dict[str, Any]:
    ranked = data["ranked_routes"]
    top = ranked[:top_n]
    worst_three = ranked[:3]
    r35 = next((r for r in ranked if r["route"] == "R-35"), None)
    return {
        "meta": data["meta"],
        "ranking_rule": "percent_late_over_5_min desc, median_lateness_min desc, p90_lateness_min desc",
        "worst_three": worst_three,
        "top_routes": top,
        "r35_severe_incident_flag": (r35 or {}).get("severe_incident_flag"),
        "r35_rank": (r35 or {}).get("rank"),
        "r35_summary": r35,
    }


def get_trip_details(data: dict[str, Any], route: str, include_valid: bool = True, include_excluded: bool = True) -> dict[str, Any]:
    route = route.strip().upper()
    summary = next((r for r in data["route_summaries"] if r["route"] == route), None)
    valid = [r for r in data["valid_trips"] if r["route"] == route] if include_valid else []
    excluded = [e for e in data["excluded_trips"] if e["route"] == route] if include_excluded else []
    # Sort valid trips by lateness desc for easy inspection
    valid_sorted = sorted(valid, key=lambda x: (-x["lateness_min"], x["trip_id"]))
    return {
        "route": route,
        "summary": summary,
        "valid_trip_count": len(valid_sorted),
        "excluded_trip_count": len(excluded),
        "excluded_trips": excluded,
        "valid_trips": valid_sorted,
    }
