"""Bounded checks of committed inputs and actual notebook feature code.

No notebook is executed in full, no estimator is fitted, and no data is
downloaded. Extracting the existing definitions avoids maintaining a second
implementation of the analysis in the tests.
"""

import ast
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import unittest

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
NOTEBOOK = ROOT / "mbta_bus_delay_modeling_.ipynb"
CELLS = [
    ast.parse("".join(cell["source"]))
    for cell in json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]
    if cell["cell_type"] == "code"
]


def assignment(name):
    for cell in CELLS:
        for node in ast.walk(cell):
            if isinstance(node, ast.Assign) and any(
                isinstance(target, ast.Name) and target.id == name
                for target in node.targets
            ):
                return node
    raise AssertionError(f"Notebook assignment not found: {name}")


def execute_nodes(nodes, namespace):
    module = ast.Module(body=nodes, type_ignores=[])
    exec(compile(module, str(NOTEBOOK), "exec"), namespace)


def feature_namespace():
    namespace = {"np": np, "pd": pd, "DATA": DATA}
    for name in ("ROUTE_ALIAS", "TARGET", "PERIODS", "FEATURES", "FEATURES_P", "MIN_N", "CUTOFF"):
        execute_nodes([assignment(name)], namespace)
    for name in ("norm_route", "build_features"):
        definitions = [
            node for cell in CELLS for node in cell.body
            if isinstance(node, ast.FunctionDef) and node.name == name
        ]
        if len(definitions) != 1:
            raise AssertionError(f"Expected one notebook definition of {name}")
        execute_nodes(definitions, namespace)
    return namespace


class ProjectChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scope = feature_namespace()

    def test_processed_inputs_have_valid_schema_ranges_and_keys(self):
        normalize = self.scope["norm_route"]
        for filename, keys in (
            ("route_day_delay.csv", ["route", "date"]),
            ("route_day_period_delay.csv", ["route", "date", "period"]),
        ):
            with self.subTest(file=filename):
                frame = pd.read_csv(DATA / filename, dtype={"route": str}, parse_dates=["date"])
                self.assertTrue(set(keys + ["n", "sum_delay", "on_time"]).issubset(frame.columns))
                self.assertFalse(frame.empty)
                self.assertTrue(frame[keys].notna().all().all())
                frame["route"] = frame.route.map(normalize)
                self.assertTrue(frame.route.str.len().gt(0).all())
                self.assertFalse(frame.duplicated(keys).any(), "Duplicate observation keys")
                self.assertTrue(np.isfinite(frame[["n", "sum_delay", "on_time"]]).all().all())
                self.assertTrue(frame.n.gt(0).all(), "Mean delay requires a positive count")
                self.assertTrue(frame.n.eq(np.floor(frame.n)).all())
                self.assertTrue(frame.on_time.between(0, frame.n).all())
                self.assertTrue(frame.on_time.eq(np.floor(frame.on_time)).all())
                if "period" in frame:
                    self.assertTrue(frame.period.isin(self.scope["PERIODS"]).all())

        ridership = pd.read_csv(DATA / "ridership_route_season.csv", dtype={"route": str})
        self.assertTrue({"route", "season", "boardings"}.issubset(ridership.columns))
        self.assertTrue(np.isfinite(ridership.boardings).all())
        self.assertTrue(ridership.boardings.ge(0).all())
        self.assertTrue(ridership.season.eq("Fall 2023").any())

        travel = pd.read_csv(DATA / "travel_time_all_routes.csv", dtype={"route": str})
        self.assertTrue({"route", "scheduled (min)"}.issubset(travel.columns))
        self.assertFalse(travel.route.map(normalize).duplicated().any())
        self.assertTrue(np.isfinite(travel["scheduled (min)"]).all())
        self.assertTrue(travel["scheduled (min)"].gt(0).all())

        demographics = pd.read_csv(DATA / "route_demographics_over_time.csv", dtype={"route": str})
        columns = ["minority 2015-17 %", "low-income 2015-17 %"]
        self.assertTrue(set(["route"] + columns).issubset(demographics.columns))
        self.assertFalse(demographics.route.map(normalize).duplicated().any())
        for column in columns:
            observed = demographics[column].dropna()
            self.assertFalse(observed.empty)
            self.assertTrue(observed.between(0, 100).all())

    def test_lags_exclude_current_and_future_observations(self):
        dates = pd.bdate_range("2024-09-02", periods=18)
        cutoff = dates[10]
        lag_columns = ["lag7", "lag28", "lag_sameweekday", "hist_days", "log_nlag"]

        for periods in (None, ("am_peak", "pm_peak")):
            with self.subTest(period_model=periods is not None):
                records = []
                for route in ("1", "28"):
                    for period_index, period in enumerate(periods or (None,)):
                        for index, date in enumerate([pd.Timestamp("2020-01-02"), *dates]):
                            count = 20 + index
                            delay = 1 + index + 10 * period_index
                            record = {"route": route, "date": date, "n": count,
                                      "sum_delay": delay * count * 60, "delay": delay}
                            if periods:
                                record["period"] = period
                            records.append(record)
                raw = pd.DataFrame(records)
                keys = ("route", "period") if periods else ("route",)
                original = self.scope["build_features"](raw, keys=keys)

                changed = raw.copy()
                selected = changed.route.eq("1") & changed.date.ge(cutoff)
                if periods:
                    selected &= changed.period.eq("am_peak")
                changed.loc[selected, "n"] *= 5
                changed.loc[selected, "delay"] += 1000
                changed.loc[selected, "sum_delay"] = (
                    changed.loc[selected, "delay"] * changed.loc[selected, "n"] * 60
                )
                revised = self.scope["build_features"](changed, keys=keys)

                through_today = original.date.le(cutoff)
                pd.testing.assert_frame_equal(
                    original.loc[through_today, ["date", *keys, *lag_columns]],
                    revised.loc[through_today, ["date", *keys, *lag_columns]],
                )
                today = original.route.eq("1") & original.date.eq(cutoff)
                if periods:
                    today &= original.period.eq("am_peak")
                self.assertTrue(original.loc[today, lag_columns].notna().all().all())
                self.assertTrue(revised.loc[today, "delay"].gt(original.loc[today, "delay"]).all())

                if periods:
                    # A change to AM-peak history must not contaminate PM-peak lags.
                    pm = original.period.eq("pm_peak")
                    pd.testing.assert_frame_equal(
                        original.loc[pm, lag_columns], revised.loc[pm, lag_columns]
                    )

    def test_demographic_join_preserves_eligible_rows_and_targets(self):
        namespace = self.scope.copy()
        historical = pd.read_csv(DATA / "route_demographics_over_time.csv", dtype={"route": str})
        covered_routes = historical.route.map(namespace["norm_route"]).tolist()[:2]
        uncovered_route = "UNOBSERVED_TEST_ROUTE"
        self.assertNotIn(uncovered_route, historical.route.map(namespace["norm_route"]).tolist())

        records = []
        for route in [*covered_routes, uncovered_route]:
            for date in pd.to_datetime(["2024-09-27", "2024-10-02"]):
                records.append({"route": route, "date": date, "period": "am_peak", "n": 25})
        records.append({"route": uncovered_route, "date": pd.Timestamp("2024-10-02"),
                        "period": "evening", "n": 5})
        frame = pd.DataFrame(records)
        frame["delay"] = np.arange(len(frame), dtype=float) + 1
        frame["sum_delay"] = frame.delay * frame.n * 60
        for index, feature in enumerate(namespace["FEATURES_P"]):
            frame[feature] = index + np.arange(len(frame), dtype=float) / 10

        eligible = frame[frame.n >= namespace["MIN_N"]].copy()
        namespace.update({
            "HAS_PERIOD": True,
            "dp_all": frame.copy(),
            "train_p": eligible[eligible.date < namespace["CUTOFF"]].copy(),
            "test_p": eligible[eligible.date >= namespace["CUTOFF"]].copy(),
        })
        merge_cell = next(
            cell for cell in CELLS
            if any(isinstance(node, ast.Assign) and any(
                isinstance(target, ast.Name) and target.id == "dp_demo_all"
                for target in node.targets
            ) for node in cell.body)
        )
        # This cell only reads the local survey and joins features; it fits no model.
        with redirect_stdout(io.StringIO()):
            exec(compile(merge_cell, str(NOTEBOOK), "exec"), namespace)

        pd.testing.assert_frame_equal(namespace["dp_all"], frame)
        pd.testing.assert_frame_equal(namespace["dp_demo_all"][frame.columns], frame)
        self.assertEqual(namespace["DEMO_FEATURES"], ["minority_pct", "low_income_pct"])
        for original, augmented in (("train_p", "train_pd"), ("test_p", "test_pd")):
            pd.testing.assert_frame_equal(
                namespace[original].reset_index(drop=True),
                namespace[augmented][frame.columns].reset_index(drop=True),
            )
            added = namespace[augmented]
            missing = added.route.eq(uncovered_route)
            self.assertTrue(missing.any(), "Uncovered routes must remain in the comparison")
            self.assertTrue(added.loc[missing, namespace["DEMO_FEATURES"]].isna().all().all())
            self.assertTrue(added.loc[~missing, namespace["DEMO_FEATURES"]].notna().all().all())


if __name__ == "__main__":
    unittest.main()
