"""Deterministic contract tests for set100-algos.ipynb.

These tests use only the Python standard library so the notebook structure can be checked even
when its research dependencies are installed only in the Jupyter kernel.
"""

import ast
import json
import unittest
from pathlib import Path


NOTEBOOK = Path(__file__).with_name("set100-algos.ipynb")


class Set100NotebookContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.notebook = json.loads(NOTEBOOK.read_text())
        cls.source = "\n".join(
            "".join(cell.get("source", []))
            for cell in cls.notebook["cells"]
            if cell["cell_type"] == "code"
        )

    def test_notebook_is_valid_nbformat_v4(self):
        self.assertEqual(self.notebook["nbformat"], 4)
        self.assertGreaterEqual(self.notebook["nbformat_minor"], 5)

    def test_supports_point_in_time_membership(self):
        self.assertIn("effective_from", self.source)
        self.assertIn("effective_to", self.source)
        self.assertIn("membership_on", self.source)

    def test_bootstraps_current_set100_when_csv_is_absent(self):
        self.assertIn("CURRENT_SET100_H2_2026", self.source)
        self.assertIn("current_set100_membership", self.source)
        self.assertIn("assert len(CURRENT_SET100_H2_2026) == 100", self.source)
        self.assertNotIn("raise FileNotFoundError", self.source)

    def test_uses_adjusted_repaired_prices_and_explicit_dates(self):
        self.assertIn("import scipy", self.source)
        self.assertIn("MIN_USABLE_ROWS = 250", self.source)
        self.assertIn("len(frame) < MIN_USABLE_ROWS", self.source)
        self.assertIn(".csv.gz", self.source)
        self.assertIn("pd.read_csv(path, index_col=\"Date\", parse_dates=[\"Date\"])", self.source)
        self.assertNotIn("pickle.load", self.source)
        self.assertNotIn("pickle.dump", self.source)
        self.assertIn("auto_adjust=True", self.source)
        self.assertIn("repair=True", self.source)
        self.assertIn("start=DOWNLOAD_START", self.source)
        self.assertIn("end=DOWNLOAD_END", self.source)

    def test_signal_enters_early_dip_reversal_and_remains_long_only(self):
        self.assertIn("dip_setup", self.source)
        self.assertIn("macd_improving", self.source)
        self.assertIn("controlled_sma_break", self.source)
        self.assertIn("market_regime", self.source)
        self.assertNotIn("macd_cross_up", self.source)
        self.assertNotIn("SHORT_SIGNAL", self.source)

    def test_portfolio_models_fill_risk_costs_and_mark_to_market(self):
        for required in (
            "next_open",
            "risk_sized_shares",
            "COMMISSION_RATE",
            "SLIPPAGE_RATE",
            "mark_to_market",
            "MAX_POSITIONS",
        ):
                self.assertIn(required, self.source)

    def test_exit_locks_profit_before_lagging_macd_or_sma200(self):
        for required in (
            "EMA10",
            "EMA20",
            "breakeven_stop",
            "profit_lock_stop",
            "momentum_fade",
            "TIME_STOP_BARS = 10",
            "TRAIL_ATR = 1.75",
        ):
            self.assertIn(required, self.source)

    def test_notebook_contains_synthetic_behavior_checks(self):
        self.assertIn("run_synthetic_checks", self.source)
        self.assertIn("assert entries.sum() == 1", self.source)
        self.assertIn("assert extended.loc[entry_date, \"MACD_HIST\"] < 0", self.source)
        self.assertIn("assert shares == 200", self.source)

    def test_every_code_cell_parses(self):
        for cell in self.notebook["cells"]:
            if cell["cell_type"] == "code":
                ast.parse("".join(cell.get("source", [])))


if __name__ == "__main__":
    unittest.main()
