from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from mcp_server.analysis import get_route_summaries, get_trip_details, get_worst_routes, load_and_analyze


DATA_DIR = Path(__file__).resolve().parents[1] / "assignment" / "data"
TRIPS = DATA_DIR / "trips.csv"
SCHEDULE = DATA_DIR / "schedule_v2.csv"


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)


class AnalysisTests(unittest.TestCase):
    def test_timezone_conversion_t1_02864_is_valid_after_ist_normalization(self) -> None:
        data = load_and_analyze(TRIPS, SCHEDULE)
        t = next(r for r in data["valid_trips"] if r["trip_id"] == "T1-02864")
        self.assertEqual(t["tz_offset"], "+00:00")
        self.assertEqual(t["actual_arrival_ist"], "2026-08-03 07:02")
        self.assertAlmostEqual(t["actual_runtime_min"], 48.0)
        self.assertAlmostEqual(t["lateness_min"], -2.0)
        excluded_ids = {e["trip_id"] for e in data["excluded_trips"]}
        self.assertNotIn("T1-02864", excluded_ids)

    def test_schedule_override_applies_from_effective_date(self) -> None:
        data = load_and_analyze(TRIPS, SCHEDULE)
        # R-14 pre-effective: export runtime used (not revised 53)
        pre = next(r for r in data["valid_trips"] if r["trip_id"] == "T1-01667")  # R-14 2026-08-03, export rt 45
        self.assertEqual(pre["route"], "R-14")
        self.assertEqual(pre["departure_date"], "2026-08-03")
        self.assertEqual(pre["schedule_rule"], "export_scheduled_runtime_min_pre_effective_date")
        self.assertEqual(pre["applicable_scheduled_runtime_min"], 45.0)  # scheduled_runtime_min from CSV
        self.assertNotEqual(pre["applicable_scheduled_runtime_min"], 53.0)
        # post-effective R-14 uses revised 53 even though export rt differs
        post = next(r for r in data["valid_trips"] if r["trip_id"] == "T1-01701")  # R-14 2026-08-05, export rt 45
        self.assertEqual(post["schedule_rule"], "schedule_v2_revised_runtime_min_from_effective_date")
        self.assertEqual(post["applicable_scheduled_runtime_min"], 53.0)
        self.assertNotEqual(post["applicable_scheduled_runtime_min"], float(post["scheduled_runtime_min"]))
        # R-27 post-effective uses revised 45
        post27 = next(r for r in data["valid_trips"] if r["route"] == "R-27" and r["departure_date"] >= "2026-08-05")
        self.assertEqual(post27["applicable_scheduled_runtime_min"], 45.0)
        self.assertEqual(post27["schedule_rule"], "schedule_v2_revised_runtime_min_from_effective_date")

    def test_invalid_rows_excluded_with_reasons(self) -> None:
        data = load_and_analyze(TRIPS, SCHEDULE)
        excluded = {e["trip_id"]: e for e in data["excluded_trips"]}
        # 08:60 parse error
        self.assertIn("T1-00136", excluded)
        self.assertEqual(excluded["T1-00136"]["reason"], "invalid_timestamp_or_runtime")
        # arrival before departure
        self.assertIn("T1-00361", excluded)
        self.assertEqual(excluded["T1-00361"]["reason"], "negative_actual_runtime_after_ist_normalization")
        # totals
        self.assertEqual(sum(1 for e in data["excluded_trips"] if e["reason"] == "invalid_timestamp_or_runtime"), 24)
        self.assertEqual(sum(1 for e in data["excluded_trips"] if e["reason"] == "negative_actual_runtime_after_ist_normalization"), 18)

    def test_ranking_matches_agreed_result(self) -> None:
        data = load_and_analyze(TRIPS, SCHEDULE)
        worst = get_worst_routes(data, top_n=5)
        self.assertEqual([r["route"] for r in worst["worst_three"]], ["R-33", "R-27", "R-14"])
        top5 = [r["route"] for r in worst["top_routes"]]
        self.assertEqual(top5, ["R-33", "R-27", "R-14", "R-26", "R-37"])
        # spot-check the key numbers
        r33 = worst["top_routes"][0]
        self.assertEqual(r33["valid_trip_count"], 104)
        self.assertAlmostEqual(r33["percent_late_over_5_min"], 47.12, places=1)
        self.assertAlmostEqual(r33["median_lateness_min"], 5.0, places=1)
        self.assertAlmostEqual(r33["p90_lateness_min"], 10.0, places=1)

    def test_r35_severe_incident_flag_visible(self) -> None:
        data = load_and_analyze(TRIPS, SCHEDULE)
        worst = get_worst_routes(data, top_n=5)
        self.assertEqual(worst["r35_rank"], 8)
        flag = worst["r35_severe_incident_flag"]
        self.assertTrue(flag["flagged"])
        self.assertEqual(flag["date"], "2026-08-05")
        r35 = worst["r35_summary"]
        self.assertAlmostEqual(r35["percent_late_over_5_min"], 24.24, places=1)
        self.assertAlmostEqual(r35["median_lateness_min"], 2.0, places=1)
        self.assertGreater(r35["p90_lateness_min"], 45.0)
        self.assertGreater(r35["wednesday_2026_08_05"]["mean_lateness_min"], 50.0)
        self.assertLess(r35["non_wednesday"]["mean_lateness_min"], 1.0)

    def test_trip_details_include_exclusions_and_no_sensitive_fields(self) -> None:
        data = load_and_analyze(TRIPS, SCHEDULE)
        details = get_trip_details(data, "R-14")
        self.assertEqual(details["route"], "R-14")
        self.assertEqual(details["summary"]["route"], "R-14")
        self.assertTrue(any(e["trip_id"] == "T1-01691" for e in details["excluded_trips"]))
        # no sensitive fields exposed
        forbidden = {"phone", "rider_phone", "complaint", "complaint_text"}
        for t in details["valid_trips"][:5]:
            self.assertTrue(forbidden.isdisjoint(t.keys()))
        for e in details["excluded_trips"]:
            self.assertTrue(forbidden.isdisjoint(e.keys()))
            self.assertTrue(forbidden.isdisjoint(e.get("details", {}).keys()))

    def test_ranking_tie_breakers(self) -> None:
        # synthetic data to confirm tie-break: pct>5 then median then p90
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            trips = td / "trips.csv"
            sched = td / "schedule_v2.csv"
            _write_csv(sched, ["route", "revised_runtime_min", "effective_date", "note"], [])
            fieldnames = ["trip_id","route","vehicle_series","scheduled_departure","scheduled_runtime_min","actual_arrival","tz_offset","scheduled_lateness_min"]
            rows = []
            # R-A: 2/4 late>5 (50%), median 3.0, p90 6.0
            for i, lat in enumerate([6, 6, 0, 0], 1):
                rows.append({"trip_id":f"A{i}","route":"R-A","vehicle_series":"01","scheduled_departure":f"2026-08-03 0{i}:00","scheduled_runtime_min":"10","actual_arrival":f"2026-08-03 0{i}:{10+lat:02d}","tz_offset":"+05:30","scheduled_lateness_min":""})
            # R-B: 2/4 late>5 (50%), median 3.0 (tie), p90 10.0 -> beats R-A on p90
            for i, lat in enumerate([10, 6, 0, 0], 1):
                rows.append({"trip_id":f"B{i}","route":"R-B","vehicle_series":"02","scheduled_departure":f"2026-08-03 0{i}:00","scheduled_runtime_min":"10","actual_arrival":f"2026-08-03 0{i}:{10+lat:02d}","tz_offset":"+05:30","scheduled_lateness_min":""})
            # R-C: 2/4 late>5 (50%), median 5.5 -> beats A/B on median
            for i, lat in enumerate([6, 6, 5, 0], 1):
                rows.append({"trip_id":f"C{i}","route":"R-C","vehicle_series":"03","scheduled_departure":f"2026-08-03 0{i}:00","scheduled_runtime_min":"10","actual_arrival":f"2026-08-03 0{i}:{10+lat:02d}","tz_offset":"+05:30","scheduled_lateness_min":""})
            # R-D: 1/4 late>5 (25%) -> loses on primary metric
            for i, lat in enumerate([6, 0, 0, 0], 1):
                rows.append({"trip_id":f"D{i}","route":"R-D","vehicle_series":"04","scheduled_departure":f"2026-08-03 0{i}:00","scheduled_runtime_min":"10","actual_arrival":f"2026-08-03 0{i}:{10+lat:02d}","tz_offset":"+05:30","scheduled_lateness_min":""})
            _write_csv(trips, fieldnames, rows)
            data = load_and_analyze(trips, sched)
            ranked = {r["route"]: r for r in data["ranked_routes"]}
            order = [r["route"] for r in data["ranked_routes"]]
            # same %>5 for A/B/C
            self.assertEqual(ranked["R-A"]["percent_late_over_5_min"], 50.0)
            self.assertEqual(ranked["R-B"]["percent_late_over_5_min"], 50.0)
            self.assertEqual(ranked["R-C"]["percent_late_over_5_min"], 50.0)
            # median tie-break: C (5.5) > A/B (3.0)
            self.assertGreater(ranked["R-C"]["median_lateness_min"], ranked["R-A"]["median_lateness_min"])
            # p90 tie-break when pct+median tie: B (p90 8.8) > A (p90 6.0)
            self.assertEqual(ranked["R-A"]["median_lateness_min"], ranked["R-B"]["median_lateness_min"])
            self.assertGreater(ranked["R-B"]["p90_lateness_min"], ranked["R-A"]["p90_lateness_min"])
            self.assertEqual(order, ["R-C", "R-B", "R-A", "R-D"])


if __name__ == "__main__":
    unittest.main()
