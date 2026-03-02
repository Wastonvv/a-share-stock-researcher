#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
from datetime import date
from pathlib import Path


def _today_str() -> str:
    return date.today().isoformat()


def _safe_ticker(ticker: str) -> str:
    """Validate and normalize A-share ticker format."""
    t = ticker.strip().upper()
    # Remove trailing dot-suffix for validation, then re-add
    base = t
    suffix = ""
    if t.endswith((".SH", ".SZ", ".BJ")):
        base = t[:-3]
        suffix = t[-3:]

    if not (len(base) == 6 and base.isdigit()):
        raise ValueError(f"Invalid ticker: {ticker}. Expected 6-digit code like 600519 or 600519.SH")

    # Validate exchange suffix matches code prefix
    if suffix:
        prefix = base[0]
        if suffix == ".SH" and prefix not in ("6",):
            print(f"Warning: ticker {t} - SH exchange typically has 6xxxxx codes")
        elif suffix == ".SZ" and prefix not in ("0", "3", "2"):
            print(f"Warning: ticker {t} - SZ exchange typically has 0/3/2xxxxx codes")
        elif suffix == ".BJ" and prefix not in ("4", "8"):
            print(f"Warning: ticker {t} - BJ exchange typically has 4/8xxxxx codes")

    return t if suffix else base


REPORT_TEMPLATE = """# {ticker}（{company}）A股投研报告（{asof}）

> 免责声明：以下内容仅用于信息整理与分析，不构成任何投资建议。

> **数据截止日：{asof}**

---

## 目录
1. [结论摘要](#1-结论摘要)
2. [公司与业务概览](#2-公司与业务概览)
3. [行业与竞争格局](#3-行业与竞争格局)
4. [财务拆解](#4-财务拆解)
5. [治理与资本运作](#5-治理与资本运作)
6. [情绪面与资金面分析](#6-情绪面与资金面分析)
7. [估值与情景](#7-估值与情景)
8. [风险清单与跟踪指标](#8-风险清单与跟踪指标)

---

## 1. 结论摘要（1页内）
- **核心观点**：
- **关键依据**（3–5条）：
  1.
  2.
  3.
- **主要风险**（3–5条）：
  1.
  2.
  3.
- **情绪面判断**：偏乐观 / 中性 / 偏悲观（与基本面匹配度：一致 / 分歧）
- **需要跟踪的指标与触发条件**：

## 2. 公司与业务概览
- 主营业务与收入结构：
- 商业模式与定价权：
- 关键客户/供应商与集中度（如可得）：
- 特殊状态：☐ ST/*ST ☐ 北交所 ☐ AH 双重上市 ☐ 定增/可转债在途

## 3. 行业与竞争格局
- 行业空间与周期位置：
- 主要竞争对手与对标指标（见同业对标表）：
- 护城河证据（份额/成本/品牌/渠道/技术）：

## 4. 财务拆解（近3–5年趋势）

### 4.1 DuPont 分解

| 指标 | FY-4 | FY-3 | FY-2 | FY-1 | Latest |
|:-----|-----:|-----:|-----:|-----:|-------:|
| ROE | | | | | |
| 净利率 | | | | | |
| 总资产周转率 | | | | | |
| 权益乘数 | | | | | |

### 4.2 收入与利润（量价、结构、毛利）

### 4.3 费用结构与经营杠杆

### 4.4 现金流与营运资本（CFO/FCF、应收/存货/合同负债）

### 4.5 资产负债表与偿债（净负债、利息覆盖、或有事项）

### 4.6 会计/治理红旗检查

| 红旗项 | 是否存在 | 严重程度 | 说明 |
|:-------|:---------|:---------|:-----|
| 应收/存货异常 | | | |
| 现金质量问题 | | | |
| 利润质量问题 | | | |
| 关联交易 | | | |
| 商誉风险 | | | |
| 质押/减持 | | | |
| 再融资依赖 | | | |
| 审计/内控问题 | | | |

## 5. 治理与资本运作
- 股东结构与质押/减持：
- 关联交易与同业竞争：
- 再融资/回购/分红/股权激励：
- 监管问询函/关注函（如有）：

## 6. 情绪面与资金面分析

### 6.1 情绪面综合评估

**整体情绪判断**：偏乐观 / 中性 / 偏悲观

| 维度 | 现状 | 趋势 | 信号强度 |
|:-----|:-----|:-----|:---------|
| 量价关系 | | | |
| 资金流向 | | | |
| 机构行为 | | | |
| 分析师预期 | | | |
| 舆情热度 | | | |

**与基本面的匹配度**：
**需关注的情绪面风险**：

### 6.2 资金流向明细

| 指标 | 近5日 | 近20日 | 近60日 | 趋势 |
|:-----|------:|------:|-------:|:-----|
| 主力净流入（万元） | | | | |
| 北向资金净买入（万元） | | | | |
| 融资余额（亿元） | | | | |
| 融券余额（万元） | | | | |

### 6.3 机构持仓与分析师预期

- 最近一期基金持仓变动：
- 分析师覆盖数量：
- 一致预期 EPS（当年/次年）：
- 目标价区间：

## 7. 估值与情景（Bull/Base/Bear）

### 7.1 估值方法与关键假设

| 方法 | Bull | Base | Bear | 关键假设 |
|:-----|-----:|-----:|-----:|:---------|
| PE | | | | |
| PB | | | | |
| EV/EBITDA | | | | |
| DCF | | | | |

### 7.2 敏感性分析

### 7.3 估值区间与安全边际

## 8. 风险清单与跟踪指标

### 8.1 风险清单

| 风险 | 概率 | 影响 | 预警信号 | 对冲思路 |
|:-----|:-----|:-----|:---------|:---------|
| | | | | |

### 8.2 跟踪指标表

| KPI | 当前值 | Bull 阈值 | Bear 阈值 | 频率 | 数据源 |
|:----|------:|--------:|--------:|:-----|:------|
| | | | | | |

### 8.3 观点改变条件
- **转为更乐观**：
- **转为更悲观**：
- **需要重新评估**：
"""


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Initialize an A-share investment research workspace under "
                    "<project_root>/investment-research-cn/<TICKER>/"
    )
    parser.add_argument("--project-root", required=True,
                        help="Project root directory (absolute path recommended).")
    parser.add_argument("--ticker", required=True,
                        help="Ticker like 600519.SH or 600519.")
    parser.add_argument("--company", required=True,
                        help="Company name.")
    parser.add_argument("--asof", default=_today_str(),
                        help="Report date (YYYY-MM-DD). Default: today.")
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
        report_path.write_text(
            REPORT_TEMPLATE.format(ticker=ticker, company=company, asof=asof),
            encoding="utf-8",
        )

    print(str(out_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
