#!/usr/bin/env python3
from __future__ import annotations

import argparse
from dataclasses import dataclass


def _f(x: float) -> str:
    return f"{x:,.4f}".rstrip("0").rstrip(".")


# ── PE ──

def pe_price(eps: float, pe: float) -> float:
    return eps * pe


# ── PB ──

def pb_price(bvps: float, pb: float) -> float:
    return bvps * pb


# ── EV/EBITDA ──

def ev_ebitda_price(ebitda: float, ev_multiple: float, net_debt: float, shares: float) -> float:
    """Enterprise value = EBITDA * multiple; Equity value = EV - net_debt."""
    ev = ebitda * ev_multiple
    equity = ev - net_debt
    return equity / shares


# ── PEG ──

def peg_price(eps: float, growth_pct: float, target_peg: float) -> float:
    """Implied PE = PEG * growth%; price = EPS * implied_PE."""
    implied_pe = target_peg * growth_pct
    return eps * implied_pe


# ── DDM (Gordon Growth Model) ──

@dataclass(frozen=True)
class DdmInputs:
    dps0: float        # current dividend per share
    growth: float      # dividend growth rate (e.g. 0.05)
    cost_of_equity: float  # e.g. 0.10


def ddm_price(inp: DdmInputs) -> float:
    if inp.cost_of_equity <= inp.growth:
        raise ValueError("cost_of_equity must be > growth for DDM")
    d1 = inp.dps0 * (1.0 + inp.growth)
    return d1 / (inp.cost_of_equity - inp.growth)


# ── Two-Stage DCF ──

@dataclass(frozen=True)
class DcfInputs:
    fcf0: float
    growth: float
    years: int
    discount: float
    terminal_growth: float
    net_debt: float
    shares: float


def dcf_value_per_share(inp: DcfInputs) -> float:
    if inp.years <= 0:
        raise ValueError("years must be positive")
    if inp.discount <= inp.terminal_growth:
        raise ValueError("discount must be > terminal_growth")

    pv = 0.0
    fcf = inp.fcf0
    for t in range(1, inp.years + 1):
        fcf *= 1.0 + inp.growth
        pv += fcf / ((1.0 + inp.discount) ** t)

    terminal_fcf = fcf * (1.0 + inp.terminal_growth)
    terminal_value = terminal_fcf / (inp.discount - inp.terminal_growth)
    pv_terminal = terminal_value / ((1.0 + inp.discount) ** inp.years)

    equity_value = pv + pv_terminal - inp.net_debt
    return equity_value / inp.shares


# ── Three-Stage DCF ──

@dataclass(frozen=True)
class Dcf3Inputs:
    fcf0: float
    growth_high: float       # stage 1 growth
    years_high: int          # stage 1 years
    growth_transition: float # stage 2 growth (linear fade to terminal)
    years_transition: int    # stage 2 years
    terminal_growth: float   # perpetual growth
    discount: float
    net_debt: float
    shares: float


def dcf3_value_per_share(inp: Dcf3Inputs) -> float:
    if inp.discount <= inp.terminal_growth:
        raise ValueError("discount must be > terminal_growth")

    pv = 0.0
    fcf = inp.fcf0
    t = 0

    # Stage 1: high growth
    for _ in range(inp.years_high):
        t += 1
        fcf *= 1.0 + inp.growth_high
        pv += fcf / ((1.0 + inp.discount) ** t)

    # Stage 2: transition (linear fade from growth_transition to terminal_growth)
    for i in range(inp.years_transition):
        t += 1
        w = (i + 1) / inp.years_transition
        g = inp.growth_transition * (1 - w) + inp.terminal_growth * w
        fcf *= 1.0 + g
        pv += fcf / ((1.0 + inp.discount) ** t)

    # Terminal value
    terminal_fcf = fcf * (1.0 + inp.terminal_growth)
    terminal_value = terminal_fcf / (inp.discount - inp.terminal_growth)
    pv_terminal = terminal_value / ((1.0 + inp.discount) ** t)

    equity_value = pv + pv_terminal - inp.net_debt
    return equity_value / inp.shares


# ── Sensitivity Table ──

def sensitivity_table(
    fcf0: float,
    growth_values: list[float],
    discount_values: list[float],
    years: int,
    terminal_growth: float,
    net_debt: float,
    shares: float,
) -> str:
    """Generate a Markdown sensitivity table: growth × discount → value per share."""
    # Header
    header = "| growth \\ discount |"
    sep = "|:---|"
    for d in discount_values:
        header += f" {d:.1%} |"
        sep += "---:|"

    rows = [header, sep]
    for g in growth_values:
        row = f"| {g:.1%} |"
        for d in discount_values:
            inp = DcfInputs(
                fcf0=fcf0, growth=g, years=years,
                discount=d, terminal_growth=terminal_growth,
                net_debt=net_debt, shares=shares,
            )
            try:
                v = dcf_value_per_share(inp)
                row += f" {_f(v)} |"
            except ValueError:
                row += " N/A |"
        rows.append(row)
    return "\n".join(rows)


# ── CLI ──

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Quick valuation calculator (PE/PB/EV-EBITDA/PEG/DDM/DCF/DCF3/Sensitivity). "
                    "Output is for analysis only, not investment advice."
    )
    sub = parser.add_subparsers(dest="mode", required=True)

    # PE
    pe = sub.add_parser("pe", help="Implied price = EPS * PE")
    pe.add_argument("--eps", type=float, required=True, help="Earnings per share.")
    pe.add_argument("--pe", type=float, required=True, help="Target PE multiple.")

    # PB
    pb = sub.add_parser("pb", help="Implied price = BVPS * PB")
    pb.add_argument("--bvps", type=float, required=True, help="Book value per share.")
    pb.add_argument("--pb", type=float, required=True, help="Target PB multiple.")

    # EV/EBITDA
    eveb = sub.add_parser("ev-ebitda", help="EV/EBITDA valuation")
    eveb.add_argument("--ebitda", type=float, required=True, help="EBITDA (same unit as net_debt).")
    eveb.add_argument("--multiple", type=float, required=True, help="Target EV/EBITDA multiple.")
    eveb.add_argument("--net-debt", type=float, default=0.0, help="Net debt (debt - cash). Default: 0")
    eveb.add_argument("--shares", type=float, required=True, help="Shares outstanding.")

    # PEG
    pegp = sub.add_parser("peg", help="PEG valuation: implied price = EPS * PEG * growth%")
    pegp.add_argument("--eps", type=float, required=True, help="Earnings per share.")
    pegp.add_argument("--growth-pct", type=float, required=True, help="Earnings growth in percent, e.g. 25 for 25%.")
    pegp.add_argument("--target-peg", type=float, default=1.0, help="Target PEG ratio (default: 1.0).")

    # DDM
    ddm = sub.add_parser("ddm", help="Gordon Growth Dividend Discount Model")
    ddm.add_argument("--dps", type=float, required=True, help="Current dividend per share.")
    ddm.add_argument("--growth", type=float, required=True, help="Dividend growth rate, e.g. 0.05")
    ddm.add_argument("--coe", type=float, required=True, help="Cost of equity, e.g. 0.10")

    # DCF (two-stage)
    dcf = sub.add_parser("dcf", help="Two-stage DCF with Gordon terminal value")
    dcf.add_argument("--fcf0", type=float, required=True, help="Current free cash flow.")
    dcf.add_argument("--growth", type=float, required=True, help="Stage-1 annual growth rate, e.g. 0.10")
    dcf.add_argument("--years", type=int, default=5, help="Stage-1 years (default: 5)")
    dcf.add_argument("--discount", type=float, required=True, help="Discount rate, e.g. 0.12")
    dcf.add_argument("--terminal-growth", type=float, default=0.03, help="Terminal growth (default: 0.03)")
    dcf.add_argument("--net-debt", type=float, default=0.0, help="Net debt (debt - cash). Default: 0")
    dcf.add_argument("--shares", type=float, required=True, help="Shares outstanding.")

    # DCF3 (three-stage)
    dcf3 = sub.add_parser("dcf3", help="Three-stage DCF (high -> transition -> terminal)")
    dcf3.add_argument("--fcf0", type=float, required=True, help="Current free cash flow.")
    dcf3.add_argument("--growth-high", type=float, required=True, help="Stage-1 growth rate, e.g. 0.20")
    dcf3.add_argument("--years-high", type=int, default=5, help="Stage-1 years (default: 5)")
    dcf3.add_argument("--growth-transition", type=float, required=True, help="Stage-2 starting growth rate, e.g. 0.12")
    dcf3.add_argument("--years-transition", type=int, default=5, help="Stage-2 transition years (default: 5)")
    dcf3.add_argument("--terminal-growth", type=float, default=0.03, help="Perpetual growth (default: 0.03)")
    dcf3.add_argument("--discount", type=float, required=True, help="Discount rate, e.g. 0.10")
    dcf3.add_argument("--net-debt", type=float, default=0.0, help="Net debt. Default: 0")
    dcf3.add_argument("--shares", type=float, required=True, help="Shares outstanding.")

    # Sensitivity
    sens = sub.add_parser("sensitivity", help="Sensitivity table: growth × discount → DCF value/share")
    sens.add_argument("--fcf0", type=float, required=True, help="Current free cash flow.")
    sens.add_argument("--growth-range", type=str, required=True,
                      help="Comma-separated growth rates, e.g. '0.05,0.08,0.10,0.12,0.15'")
    sens.add_argument("--discount-range", type=str, required=True,
                      help="Comma-separated discount rates, e.g. '0.08,0.10,0.12,0.14'")
    sens.add_argument("--years", type=int, default=5, help="Stage-1 years (default: 5)")
    sens.add_argument("--terminal-growth", type=float, default=0.03, help="Terminal growth (default: 0.03)")
    sens.add_argument("--net-debt", type=float, default=0.0, help="Net debt. Default: 0")
    sens.add_argument("--shares", type=float, required=True, help="Shares outstanding.")

    args = parser.parse_args()

    if args.mode == "pe":
        price = pe_price(args.eps, args.pe)
        print(f"Implied price = EPS * PE = {_f(args.eps)} * {_f(args.pe)} = {_f(price)}")
        return 0

    if args.mode == "pb":
        price = pb_price(args.bvps, args.pb)
        print(f"Implied price = BVPS * PB = {_f(args.bvps)} * {_f(args.pb)} = {_f(price)}")
        return 0

    if args.mode == "ev-ebitda":
        price = ev_ebitda_price(args.ebitda, args.multiple, args.net_debt, args.shares)
        ev = args.ebitda * args.multiple
        equity = ev - args.net_debt
        print(f"EV = EBITDA * multiple = {_f(args.ebitda)} * {_f(args.multiple)} = {_f(ev)}")
        print(f"Equity = EV - net_debt = {_f(ev)} - {_f(args.net_debt)} = {_f(equity)}")
        print(f"Price/share = {_f(equity)} / {_f(args.shares)} = {_f(price)}")
        return 0

    if args.mode == "peg":
        price = peg_price(args.eps, args.growth_pct, args.target_peg)
        implied_pe = args.target_peg * args.growth_pct
        print(f"Implied PE = PEG * growth% = {_f(args.target_peg)} * {_f(args.growth_pct)} = {_f(implied_pe)}")
        print(f"Implied price = EPS * PE = {_f(args.eps)} * {_f(implied_pe)} = {_f(price)}")
        return 0

    if args.mode == "ddm":
        inp = DdmInputs(dps0=args.dps, growth=args.growth, cost_of_equity=args.coe)
        price = ddm_price(inp)
        d1 = args.dps * (1.0 + args.growth)
        print(f"D1 = DPS * (1+g) = {_f(args.dps)} * (1+{_f(args.growth)}) = {_f(d1)}")
        print(f"Price = D1 / (ke - g) = {_f(d1)} / ({_f(args.coe)} - {_f(args.growth)}) = {_f(price)}")
        return 0

    if args.mode == "dcf":
        inp = DcfInputs(
            fcf0=args.fcf0, growth=args.growth, years=args.years,
            discount=args.discount, terminal_growth=args.terminal_growth,
            net_debt=args.net_debt, shares=args.shares,
        )
        vps = dcf_value_per_share(inp)
        print(f"Two-stage DCF value per share = {_f(vps)}")
        return 0

    if args.mode == "dcf3":
        inp = Dcf3Inputs(
            fcf0=args.fcf0, growth_high=args.growth_high,
            years_high=args.years_high, growth_transition=args.growth_transition,
            years_transition=args.years_transition, terminal_growth=args.terminal_growth,
            discount=args.discount, net_debt=args.net_debt, shares=args.shares,
        )
        vps = dcf3_value_per_share(inp)
        print(f"Three-stage DCF value per share = {_f(vps)}")
        return 0

    if args.mode == "sensitivity":
        growth_vals = [float(x.strip()) for x in args.growth_range.split(",")]
        discount_vals = [float(x.strip()) for x in args.discount_range.split(",")]
        table = sensitivity_table(
            fcf0=args.fcf0, growth_values=growth_vals, discount_values=discount_vals,
            years=args.years, terminal_growth=args.terminal_growth,
            net_debt=args.net_debt, shares=args.shares,
        )
        print("\nDCF Sensitivity Table (value per share):\n")
        print(table)
        return 0

    raise SystemExit("Unknown mode")


if __name__ == "__main__":
    raise SystemExit(main())
