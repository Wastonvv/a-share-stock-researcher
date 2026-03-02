#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path


def _today_str() -> str:
    return date.today().isoformat()


def _safe_ticker(ticker: str) -> str:
    t = ticker.strip().upper()
    if t.endswith((".SH", ".SZ", ".BJ")):
        return t
    if len(t) == 6 and t.isdigit():
        return t
    return t


REPORT_TEMPLATE = """# {ticker}（{company}）A股投研报告（{asof}）

> 免责声明：以下内容仅用于信息整理与分析，不构成任何投资建议。

## 1. 结论摘要（1页内）
- 核心观点：
- 关键依据（3–5条）：
- 主要风险（3–5条）：
- 需要跟踪的指标与触发条件：

## 2. 公司与业务概览
- 主营业务与收入结构：
- 商业模式与定价权：
- 关键客户/供应商与集中度（如可得）：

## 3. 行业与竞争格局
- 行业空间与周期位置：
- 主要竞争对手与对标指标：
- 护城河证据（份额/成本/品牌/渠道/技术）：

## 4. 财务拆解（近3–5年趋势）
### 4.1 收入与利润（量价、结构、毛利）
### 4.2 费用结构与经营杠杆
### 4.3 现金流与营运资本（CFO/FCF、应收/存货/合同负债）
### 4.4 资产负债表与偿债（净负债、利息覆盖、或有事项）

## 5. 治理与资本运作
- 股东结构与质押/减持：
- 关联交易与同业竞争：
- 再融资/回购/分红/股权激励：

## 6. 估值与情景（Bull/Base/Bear）
- 方法与关键假设：
- 估值区间与安全边际：

## 7. 风险清单与跟踪指标
- 风险：
- 预警信号/对冲思路：
- 跟踪表（KPI、频率、数据源）：
"""


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Initialize an A-share investment research workspace under <project_root>/investment-research-cn/<TICKER>/"
    )
    parser.add_argument("--project-root", required=True, help="Project root directory (absolute path recommended).")
    parser.add_argument("--ticker", required=True, help="Ticker like 600519.SH or 600519.")
    parser.add_argument("--company", required=True, help="Company name.")
    parser.add_argument("--asof", default=_today_str(), help="Report date (YYYY-MM-DD). Default: today.")
    args = parser.parse_args()

    project_root = Path(args.project_root).expanduser().resolve()
    ticker = _safe_ticker(args.ticker)
    company = args.company.strip()
    asof = args.asof.strip()

    out_dir = project_root / "investment-research-cn" / ticker
    tmp_dir = out_dir / "tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    report_path = out_dir / f"{ticker}-A股投研报告-{asof}.md"
    if not report_path.exists():
        report_path.write_text(REPORT_TEMPLATE.format(ticker=ticker, company=company, asof=asof), encoding="utf-8")

    print(str(out_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

