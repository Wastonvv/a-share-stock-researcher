# A股深度投研 Skill (A-Share Stock Researcher) v2.0

面向 A 股（沪深北）上市公司的结构化深度投研技能，用于 Codex/Agent 自动化生成机构研报级别的投资分析。

> **免责声明**：本工具仅用于信息整理与分析研究，不构成任何投资建议。

---

## 功能特性

- **7-Phase 深度研究协议**：从问题界定到报告输出的完整流程
- **GoT（Graph of Thoughts）分支并行**：7 个分析分支并行研究 + 自动汇合与矛盾处理
- **16 个行业模块**：覆盖银行、券商、保险、消费、新能源、半导体、医药、公用事业、房地产、汽车、军工、建筑、互联网、矿业、农业、交运
- **8 种估值方法**：PE / PB / EV-EBITDA / PEG / DDM / DCF(2阶段) / DCF(3阶段) / 敏感性分析表
- **情绪面与资金面分析**：量价关系、资金流向、机构行为、分析师预期、舆情监测
- **A 股特色场景**：ST/退市风险、定增/可转债、监管问询函、北交所、AH 溢价、DuPont 分解
- **数据时效性强制**：所有数据必须截止至分析日

---

## 目录结构

```
skills/a-share-stock-researcher/
├── SKILL.md                          # 技能入口文件（核心工作流）
├── agents/
│   └── openai.yaml                   # Agent 配置
├── references/
│   ├── deep-research-protocol.md     # 7-Phase 研究协议
│   ├── financial-analysis-framework.md # 通用财务分析框架
│   ├── industry-analysis-modules.md  # 16 个行业模块
│   ├── markdown-formatter-rules.md   # 研报排版规则
│   ├── sentiment-indicators.md       # 情绪面与资金面框架
│   └── templates/
│       ├── peer-comparison-template.md    # 同业对标表模板
│       └── tracking-indicators-template.md # 跟踪指标表模板
└── scripts/
    ├── init_research_workspace.py    # 初始化工作区
    ├── make_analysis_framework.py    # 生成分析框架
    ├── valuation_quickcalc.py        # 估值计算器
    └── test_valuation.py             # 单元测试
```

---

## 快速开始

### 1. 初始化工作区

```bash
python3 scripts/init_research_workspace.py \
  --project-root /path/to/project \
  --ticker 600519.SH \
  --company "贵州茅台" \
  --asof 2026-03-02
```

### 2. 生成分析框架

```bash
# 查看可用行业模块
python3 scripts/make_analysis_framework.py --list-modules

# 生成框架
python3 scripts/make_analysis_framework.py \
  --output /path/to/output/analysis-framework.md \
  --modules consumer
```

### 3. 估值计算

```bash
# PE 估值
python3 scripts/valuation_quickcalc.py pe --eps 2.5 --pe 25

# EV/EBITDA 估值
python3 scripts/valuation_quickcalc.py ev-ebitda --ebitda 100 --multiple 12 --net-debt 30 --shares 50

# DDM（股息折现）
python3 scripts/valuation_quickcalc.py ddm --dps 1.5 --growth 0.05 --coe 0.10

# 三阶段 DCF
python3 scripts/valuation_quickcalc.py dcf3 \
  --fcf0 10 --growth-high 0.20 --years-high 5 \
  --growth-transition 0.12 --years-transition 5 \
  --terminal-growth 0.03 --discount 0.10 --shares 20

# 敏感性分析表
python3 scripts/valuation_quickcalc.py sensitivity \
  --fcf0 10 \
  --growth-range "0.05,0.10,0.15,0.20" \
  --discount-range "0.08,0.10,0.12" \
  --shares 20
```

### 4. 运行测试

```bash
python3 scripts/test_valuation.py -v
```

---

## 依赖

- Python 3.11+（仅使用标准库，无第三方依赖）

---

## 使用触发示例

在 Codex/Agent 中使用以下自然语言触发：

- "分析 600519（贵州茅台）的最新年报，并给出三情景估值与风险清单"
- "对 300750（宁德时代）做同业对标与估值区间（PE/PB/DCF）"
- "分析 002594（比亚迪）的情绪面与资金面，结合基本面给出综合判断"
- "帮我看看 688981（中芯国际）最近的监管问询函，评估风险"
- "给我一份招商银行的深度研究框架 + 关键指标跟踪表"

---

## 版本历史

- **v2.0** (2026-03-02)：新增情绪面分析框架、16 个行业模块、8 种估值方法、GoT 分支汇合机制、A 股特殊场景覆盖、数据时效性强制、同业对标/跟踪表模板
- **v1.0**：初始版本

---

## License

MIT
