---
name: a-share-stock-researcher
description: A股（沪深北）股票投资深度研究助手。用于阅读与拆解年报/季报/公告/招股书等材料，结合公开市场与行业信息做财务质量分析、竞争格局/商业模式评估、估值建模（PE/PB/DCF/SOTP/分部估值）、情景推演、催化剂与风险清单，并输出结构化投研报告（不构成投资建议）。
allowed-tools: Read, Write, WebSearch, Bash(python3.11:*)
---

# A Share Stock Researcher（A股深度投研）

## Overview

面向 A 股上市公司的“研报式”深度分析流程：先定范围与关键问题 → 收集最关键材料 → 按框架拆财务与经营 → 建模估值与情景 → 输出可复用的结论、风险与跟踪指标。

---

## Research Mode Selection（研究模式选择）

| Mode | When to Use | Inputs |
|------|-------------|--------|
| **Materials-First（材料优先）** | 用户提供年报/季报 PDF、公告截图、Excel 财务表等 | 本地文件 |
| **Public-Info（公开信息）** | 用户未提供材料，需要先定位“最新披露”与关键公告 | WebSearch |

---

## Quick Start Workflow（快速工作流）

### Path Variables

先确定两个路径变量：
- `<project_root>`：当前会话的工作目录（所有输出写到这里）
- `<skill_dir>`：本 SKILL.md 所在目录（用于引用 `scripts/` 与 `references/`）

**IMPORTANT：运行脚本时始终使用绝对路径；不要 `cd` 进 skill 目录。**

### Step 0: Scope & Constraints（先把问题问清楚）

如果用户没有给出以下要素，先问清（最多 5 个问题，避免压迫）：
- 标的：`股票代码（6 位）+ 交易所（SH/SZ/BJ）` 或公司全称
- 目标：研究/尽调/估值/同业对比/跟踪清单
- 期限：短期（催化剂驱动）/中期（1–2 年）/长期（3–5 年）
- 风格：价值/成长/周期/事件驱动；是否接受高波动
- 输出：是否需要“结论（观点）+ 依据 + 风险 + 跟踪指标”的研报结构

### Step 1: Determine “Most Recent Disclosure”（锁定最新披露期）

**原则：永远优先分析“披露日期最新”的材料，而不是固定只看年报或只看季报。**  
如果用户没指定期次，用 WebSearch 先确定最新披露：
- 年报/半年报/三季报（按披露日期）
- 业绩预告/快报（若比定期报告更新）
- 重大事项公告（再融资、并购重组、回购、股权激励、减持/质押等）

向用户说明你的选择（带具体日期）：  
“根据检索，{公司} 最新披露为 {材料类型}（披露日期 {YYYY-MM-DD}，报告期截至 {YYYY-MM-DD}），以下以该材料为主并回溯近 3–5 年趋势。”

### Step 2: Collect Core Materials（收集“足够”材料）

优先级（从高到低）：
1) 最近 1 份定期报告（年报/半年报/三季报）  
2) 最近 3–5 年关键财务摘要（收入、利润、毛利、费用、CFO/FCF、ROE、净负债）  
3) 重大公告与资本运作（会显著改变估值/风险）  
4) 行业与同业对标（市占率、价格/量、核心 KPI、估值区间）  

如果用户已经有 PDF/截图/Excel，让用户直接提供文件；否则用 WebSearch 定位下载入口（巨潮资讯、交易所网站、公司官网投资者关系等）。

### Step 3: Generate Analysis Framework（生成分析框架）

用行业模块 + 通用财务框架拼出“本次专用框架”：

```bash
python3.11 <skill_dir>/scripts/make_analysis_framework.py \
  --output <project_root>/investment-research-cn/<TICKER>/tmp/analysis-framework-YYYY-MM-DD.md \
  --modules <module_key1,module_key2>
```

先列出可用模块：

```bash
python3.11 <skill_dir>/scripts/make_analysis_framework.py --list-modules
```

### Step 4: Execute Deep Research（按框架做“可核验”的深度研究）

执行顺序建议：
1) **商业模式与定价权**：客户是谁？付费逻辑？关键资源/渠道？  
2) **财务拆解**：量价与结构、毛利/费用、现金流与周转、资产负债表质量  
3) **竞争格局**：同业对标、行业周期位置、份额变化与护城河证据  
4) **治理与资本结构**：大股东、质押、激励、关联交易、资本开支与再融资  
5) **风险与会计红旗**：详见 `references/financial-analysis-framework.md` 的清单  

### Step 5: Valuation & Scenarios（估值与情景）

至少给出 **Bull / Base / Bear** 三情景，并明确“哪些假设变化会改变结论”。  
需要快速算估值时用脚本（不依赖第三方库）：

```bash
python3.11 <skill_dir>/scripts/valuation_quickcalc.py --help
```

### Step 6: Write, Format, Save（写成研报并落盘）

按 `references/markdown-formatter-rules.md` 统一格式，输出到：

```
<project_root>/investment-research-cn/<TICKER>/
```

---

## Reference Documents（参考资料）

| Document | Purpose |
|----------|---------|
| `references/financial-analysis-framework.md` | 通用财务/治理/风险分析框架（A股语境） |
| `references/industry-analysis-modules.md` | 行业模块（选配，按公司属性挑） |
| `references/markdown-formatter-rules.md` | 研报 Markdown 排版与清理规则 |
| `references/deep-research-protocol.md` | 7-Phase 深度研究 + GoT 分支（A股语境） |

---

## Output Location（输出目录）

```
<project_root>/investment-research-cn/<TICKER>/
├── tmp/
│   └── analysis-framework-YYYY-MM-DD.md
└── <TICKER>-A股投研报告-YYYY-MM-DD.md
```

---

## Usage Examples（触发示例）

- “分析 600519（贵州茅台）的最新年报，并给出三情景估值与风险清单”
- “对 300750（宁德时代）做同业对标与估值区间（PE/PB/DCF）”
- “给我一份 A 股银行股（招商银行）深度研究框架 + 关键指标跟踪表”
