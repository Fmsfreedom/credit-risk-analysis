# 信贷风控指标分析（Credit Risk Analysis）

模拟个人贷款数据，计算逾期率、不良率、五级分类分布、迁徙率等核心风控指标，并生成可视化报告。

## 项目背景

在金融机构信贷业务中，风控与数据分析人员需要持续监控资产质量。本项目演示了一条完整的分析链路：

**数据生成 → 指标计算 → 可视化 → 报告输出**

数据为随机生成的模拟数据，仅用于演示分析方法与代码实现，不涉及任何真实客户信息。

## 技术栈

- **Python 3.13**
- **pandas**：数据处理与指标计算
- **matplotlib**：静态可视化
- **Plotly**：交互式 HTML 看板
- **numpy**：模拟数据生成

## 核心指标口径

| 指标 | 口径 |
|------|------|
| 逾期贷款 | 逾期天数 > 0 的贷款 |
| 不良贷款 | 五级分类中的「次级、可疑、损失」 |
| 逾期率 | 逾期贷款余额 / 贷款总余额 × 100% |
| 不良率 | 不良贷款余额 / 贷款总余额 × 100% |
| 迁徙率 | 按账龄（MOB）观察五级分类的分布变化，衡量资产质量随时间的劣化规律 |

五级分类按逾期天数划分：正常（0 天）、关注（1-30 天）、次级（31-90 天）、可疑（91-180 天）、损失（>180 天）。

## 核心分析维度

| 维度 | 指标 |
|------|------|
| 资产质量 | 逾期率、不良率、五级分类分布 |
| 区域对比 | 各地区不良率横向对比 |
| 迁徙分析 | 按账龄 MOB 观察五级分类分布变化（真实业务规律：账龄越长，正常占比下降，可疑/损失占比上升）|

## 快速开始

```bash
pip install -r requirements.txt
python generate_data.py     # 生成模拟数据 loan_data.csv
python risk_analysis.py     # 计算指标并生成图表到 output/
python interactive_dashboard.py  # 生成交互式看板（本地 output/dashboard.html）
```

## 分析结果示例

![五级分类与地区不良率](output/risk_overview.png)

![逾期天数分档](output/overdue_buckets.png)

![迁徙率矩阵（按账龄 MOB）](output/migration_matrix.png)

## 目录结构

```
credit-risk-analysis/
├── generate_data.py            # 生成模拟贷款数据
├── risk_analysis.py            # 指标计算 + 迁徙率 + 可视化
├── interactive_dashboard.py    # Plotly 交互式看板
├── requirements.txt            # 依赖清单
├── loan_data.csv               # 生成的模拟数据
└── output/                     # 图表与报告输出
    ├── risk_overview.png
    ├── overdue_buckets.png
    ├── migration_matrix.png
    └── report.md
```

## 可扩展方向

- 引入真实数据源（如银行核心系统导出的明细表）
- 增加滚动率分析、滚动逾期率、Vintage 分析
- 用 Superset 做企业级交互式 BI
