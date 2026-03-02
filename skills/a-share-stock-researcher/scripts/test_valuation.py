#!/usr/bin/env python3
"""Unit tests for valuation_quickcalc.py and init_research_workspace.py"""
from __future__ import annotations

import os
import sys
import tempfile
import unittest

# Add scripts dir to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))

from valuation_quickcalc import (
    pe_price,
    pb_price,
    ev_ebitda_price,
    peg_price,
    ddm_price,
    dcf_value_per_share,
    dcf3_value_per_share,
    sensitivity_table,
    DdmInputs,
    DcfInputs,
    Dcf3Inputs,
)
from init_research_workspace import _safe_ticker


class TestPE(unittest.TestCase):
    def test_basic(self):
        self.assertAlmostEqual(pe_price(2.0, 20.0), 40.0)

    def test_zero_eps(self):
        self.assertAlmostEqual(pe_price(0.0, 25.0), 0.0)

    def test_negative_eps(self):
        self.assertAlmostEqual(pe_price(-1.0, 20.0), -20.0)


class TestPB(unittest.TestCase):
    def test_basic(self):
        self.assertAlmostEqual(pb_price(10.0, 1.5), 15.0)


class TestEVEBITDA(unittest.TestCase):
    def test_basic(self):
        # EV = 100 * 12 = 1200, Equity = 1200 - 30 = 1170, Price = 1170 / 50 = 23.4
        self.assertAlmostEqual(ev_ebitda_price(100, 12, 30, 50), 23.4)

    def test_no_debt(self):
        self.assertAlmostEqual(ev_ebitda_price(100, 10, 0, 100), 10.0)


class TestPEG(unittest.TestCase):
    def test_basic(self):
        # PEG=1, growth=25% => PE=25, EPS=2 => price=50
        self.assertAlmostEqual(peg_price(2.0, 25.0, 1.0), 50.0)

    def test_peg_half(self):
        # PEG=0.5, growth=30% => PE=15, EPS=3 => price=45
        self.assertAlmostEqual(peg_price(3.0, 30.0, 0.5), 45.0)


class TestDDM(unittest.TestCase):
    def test_basic(self):
        inp = DdmInputs(dps0=1.0, growth=0.05, cost_of_equity=0.10)
        # D1 = 1.05, Price = 1.05 / 0.05 = 21.0
        self.assertAlmostEqual(ddm_price(inp), 21.0)

    def test_invalid_coe(self):
        inp = DdmInputs(dps0=1.0, growth=0.10, cost_of_equity=0.05)
        with self.assertRaises(ValueError):
            ddm_price(inp)


class TestDCF(unittest.TestCase):
    def test_basic(self):
        inp = DcfInputs(
            fcf0=10, growth=0.10, years=5,
            discount=0.12, terminal_growth=0.03,
            net_debt=0, shares=1,
        )
        val = dcf_value_per_share(inp)
        self.assertGreater(val, 0)

    def test_with_debt(self):
        inp_no_debt = DcfInputs(fcf0=10, growth=0.10, years=5, discount=0.12,
                                terminal_growth=0.03, net_debt=0, shares=1)
        inp_with_debt = DcfInputs(fcf0=10, growth=0.10, years=5, discount=0.12,
                                  terminal_growth=0.03, net_debt=50, shares=1)
        self.assertAlmostEqual(
            dcf_value_per_share(inp_no_debt) - dcf_value_per_share(inp_with_debt),
            50.0,
        )

    def test_invalid_discount(self):
        inp = DcfInputs(fcf0=10, growth=0.10, years=5, discount=0.02,
                        terminal_growth=0.03, net_debt=0, shares=1)
        with self.assertRaises(ValueError):
            dcf_value_per_share(inp)


class TestDCF3(unittest.TestCase):
    def test_basic(self):
        inp = Dcf3Inputs(
            fcf0=10, growth_high=0.20, years_high=5,
            growth_transition=0.12, years_transition=5,
            terminal_growth=0.03, discount=0.10,
            net_debt=0, shares=1,
        )
        val = dcf3_value_per_share(inp)
        self.assertGreater(val, 0)

    def test_higher_growth_higher_value(self):
        base = Dcf3Inputs(fcf0=10, growth_high=0.15, years_high=5,
                          growth_transition=0.10, years_transition=5,
                          terminal_growth=0.03, discount=0.10, net_debt=0, shares=1)
        high = Dcf3Inputs(fcf0=10, growth_high=0.25, years_high=5,
                          growth_transition=0.15, years_transition=5,
                          terminal_growth=0.03, discount=0.10, net_debt=0, shares=1)
        self.assertGreater(dcf3_value_per_share(high), dcf3_value_per_share(base))


class TestSensitivity(unittest.TestCase):
    def test_output_is_markdown(self):
        table = sensitivity_table(
            fcf0=10,
            growth_values=[0.05, 0.10, 0.15],
            discount_values=[0.08, 0.10, 0.12],
            years=5, terminal_growth=0.03,
            net_debt=0, shares=1,
        )
        self.assertIn("|", table)
        self.assertIn("growth", table)
        lines = table.strip().split("\n")
        # Header + separator + 3 data rows = 5 lines
        self.assertEqual(len(lines), 5)


class TestSafeTicker(unittest.TestCase):
    def test_valid_sh(self):
        self.assertEqual(_safe_ticker("600519.SH"), "600519.SH")

    def test_valid_sz(self):
        self.assertEqual(_safe_ticker("000001.SZ"), "000001.SZ")

    def test_valid_bj(self):
        self.assertEqual(_safe_ticker("430047.BJ"), "430047.BJ")

    def test_bare_code(self):
        self.assertEqual(_safe_ticker("600519"), "600519")

    def test_invalid_format(self):
        with self.assertRaises(ValueError):
            _safe_ticker("abc")

    def test_invalid_short(self):
        with self.assertRaises(ValueError):
            _safe_ticker("123")


if __name__ == "__main__":
    unittest.main()
