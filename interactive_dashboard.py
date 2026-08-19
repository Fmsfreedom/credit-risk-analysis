"""
信贷风控交互式看板（Plotly）

生成交互式 HTML 看板：五级分类 / 地区不良率 / 迁徙率矩阵 / 逾期分档。
浏览器打开 output/dashboard.html 即可交互查看。
"""
import os

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

os.makedirs("output", exist_ok=True)

df = pd.read_csv("loan_data.csv")
df["loan_date"] = pd.to_datetime(df["loan_date"])

class_order = ["正常", "关注", "次级", "可疑", "损失"]
class_stats = df["five_class"].value_counts().reindex(class_order).fillna(0).astype(int)

# 地区不良率
npl_flag = df["five_class"].isin(["次级", "可疑", "损失"])
region_balance = df.groupby("region")["balance"].sum()
npl_balance = df[npl_flag].groupby("region")["balance"].sum()
region_rate = (npl_balance / region_balance * 100).reindex(region_balance.index).fillna(0)

# 迁徙率（账龄 × 五级分类）
obs = pd.Timestamp("2025-01-01")
mob = ((obs - df["loan_date"]).dt.days / 30).clip(0, 24).astype(int)
mob_bucket = pd.cut(mob, bins=[-1, 3, 6, 12, 100], labels=["0-3月", "3-6月", "6-12月", "12月+"])
migration = (
    df.groupby(mob_bucket, observed=True)["five_class"].value_counts(normalize=True).unstack() * 100
)
migration = migration.reindex(columns=class_order).fillna(0)

# 逾期天数分档
bins = [-1, 0, 30, 90, 180, 10000]
labels = ["未逾期", "M1(1-30天)", "M2(31-90天)", "M3(91-180天)", "M4+(>180天)"]
df["bucket"] = pd.cut(df["overdue_days"], bins=bins, labels=labels)
bucket = df["bucket"].value_counts().reindex(labels).fillna(0).astype(int)

# KPI
total_balance = df["balance"].sum()
overdue_rate = df[df["overdue_days"] > 0]["balance"].sum() / total_balance * 100
npl_rate = npl_balance.sum() / total_balance * 100

# ---- 看板 ----
fig = make_subplots(
    rows=2,
    cols=2,
    specs=[[{"type": "pie"}, {"type": "bar"}], [{"type": "heatmap"}, {"type": "bar"}]],
    subplot_titles=("五级分类分布", "各地区不良率（%）", "迁徙率矩阵（账龄 × 五级分类，占比%）", "逾期天数分档"),
)

fig.add_trace(go.Pie(labels=class_stats.index, values=class_stats.values), row=1, col=1)

fig.add_trace(
    go.Bar(x=region_rate.index, y=region_rate.values, marker_color="#d85a30", text=region_rate.round(2), textposition="outside"),
    row=1, col=2,
)

fig.add_trace(
    go.Heatmap(
        z=migration.values,
        x=class_order,
        y=migration.index,
        colorscale="YlOrRd",
        colorbar=dict(title="占比%"),
        text=np.round(migration.values, 2),
        texttemplate="%{text}",
    ),
    row=2, col=1,
)

fig.add_trace(go.Bar(x=bucket.index, y=bucket.values, marker_color="#378add"), row=2, col=2)

fig.update_layout(
    title=f"信贷风控交互式看板 ｜ 总余额 ¥{total_balance:,.0f} · 逾期率 {overdue_rate:.2f}% · 不良率 {npl_rate:.2f}%",
    height=800,
    showlegend=False,
)
fig.write_html("output/dashboard.html")
print("交互式看板已生成：output/dashboard.html")
