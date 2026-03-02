#!/usr/bin/env python3
from __future__ import annotations

import argparse
from dataclasses import dataclass


def _f(x: float) -> str:
    return f"{x:,.4f}".rstrip("0").rstrip(".")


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


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Quick valuation calculator (PE/PB/DCF). Output is for analysis only, not investment advice."
    )
    sub = parser.add_subparsers(dest="mode", required=True)

    pe = sub.add_parser("pe", help="Implied price = EPS * PE")
    pe.add_argument("--eps", type=float, required=True, help="Earnings per share.")
    pe.add_argument("--pe", type=float, required=True, help="Target PE multiple.")

    pb = sub.add_parser("pb", help="Implied price = BVPS * PB")
    pb.add_argument("--bvps", type=float, required=True, help="Book value per share.")
    pb.add_argument("--pb", type=float, required=True, help="Target PB multiple.")

    dcf = sub.add_parser("dcf", help="Two-stage DCF with Gordon terminal value")
    dcf.add_argument("--fcf0", type=float, required=True, help="Current free cash flow (same currency unit throughout).")
    dcf.add_argument("--growth", type=float, required=True, help="Annual growth rate for stage-1, e.g. 0.10")
    dcf.add_argument("--years", type=int, default=5, help="Stage-1 years (default: 5)")
    dcf.add_argument("--discount", type=float, required=True, help="Discount rate, e.g. 0.12")
    dcf.add_argument("--terminal-growth", type=float, default=0.03, help="Terminal growth (default: 0.03)")
    dcf.add_argument("--net-debt", type=float, default=0.0, help="Net debt (debt - cash). Default: 0")
    dcf.add_argument("--shares", type=float, required=True, help="Shares outstanding (same unit as equity value).")

    args = parser.parse_args()

    if args.mode == "pe":
        price = args.eps * args.pe
        print(f"Implied price = EPS * PE = {_f(args.eps)} * {_f(args.pe)} = {_f(price)}")
        return 0

    if args.mode == "pb":
        price = args.bvps * args.pb
        print(f"Implied price = BVPS * PB = {_f(args.bvps)} * {_f(args.pb)} = {_f(price)}")
        return 0

    if args.mode == "dcf":
        inp = DcfInputs(
            fcf0=args.fcf0,
            growth=args.growth,
            years=args.years,
            discount=args.discount,
            terminal_growth=args.terminal_growth,
            net_debt=args.net_debt,
            shares=args.shares,
        )
        vps = dcf_value_per_share(inp)
        print(f"DCF value per share ≈ {_f(vps)}")
        return 0

    raise SystemExit("Unknown mode")


if __name__ == "__main__":
    raise SystemExit(main())

