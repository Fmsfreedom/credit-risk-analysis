"""
信贷风控分析 —— 指标计算与可视化

计算逾期率、不良率、五级分类分布、地区不良率对比等核心风控指标，
并生成可视化图表与报告。
"""
import os
import pandas as pd
import matplotlib

matplotlib.use("Agg")  # 无界面环境使用
import matplotlib.pyplot as plt

# 中文字体
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

os.makedirs("output", exist_ok=True)

df = pd.read_csv("loan_data.csv")

# ===== 1. 核心指标 =====
total_loans = len(df)
total_balance = df["balance"].sum()

overdue = df[df["overdue_days"] > 0]
overdue_loans = len(overdue)
overdue_balance = overdue["balance"].sum()
overdue_rate_loans = overdue_loans / total_loans * 100
overdue_rate_balance = overdue_balance / total_balance * 100

npl = df[df["five_class"].isin(["次级", "可疑", "损失"])]
npl_loans = len(npl)
npl_balance = npl["balance"].sum()
npl_rate_balance = npl_balance / total_balance * 100

print("=" * 50)
print("信贷风控核心指标")
print("=" * 50)
print(f"贷款总笔数：{total_loans}")
print(f"贷款总余额：¥{total_balance:,.2f}")
print(f"逾期笔数：{overdue_loans}，逾期率（笔数口径）：{overdue_rate_loans:.2f}%")
print(f"逾期余额：¥{overdue_balance:,.2f}，逾期率（余额口径）：{overdue_rate_balance:.2f}%")
print(f"不良笔数：{npl_loans}")
print(f"不良余额：¥{npl_balance:,.2f}，不良率（余额口径）：{npl_rate_balance:.2f}%")

# ===== 2. 五级分类分布 =====
class_order = ["正常", "关注", "次级", "可疑", "损失"]
class_stats = df["five_class"].value_counts().reindex(class_order).fillna(0).astype(int)
class_balance = df.groupby("five_class")["balance"].sum().reindex(class_order).fillna(0)

print("\n五级分类分布：")
for c in class_order:
    print(f"  {c}：{class_stats[c]} 笔，余额 ¥{class_balance[c]:,.2f}")

# ===== 3. 地区不良率对比 =====
region_loans = df.groupby("region").size()
region_balance = df.groupby("region")["balance"].sum()
npl_balance_by_region = df[df["five_class"].isin(["次级", "可疑", "损失"])].groupby("region")["balance"].sum()
region_stats = pd.DataFrame(
    {"贷款笔数": region_loans, "贷款余额": region_balance, "不良余额": npl_balance_by_region}
).fillna(0)
region_stats["不良率"] = region_stats["不良余额"] / region_stats["贷款余额"] * 100
print("\n各地区不良率：")
print(region_stats.round(2))

# ===== 4. 逾期天数分档 =====
bins = [-1, 0, 30, 90, 180, 10000]
labels = ["未逾期", "M1(1-30天)", "M2(31-90天)", "M3(91-180天)", "M4+(>180天)"]
df["bucket"] = pd.cut(df["overdue_days"], bins=bins, labels=labels)
bucket_stats = df["bucket"].value_counts().reindex(labels).fillna(0).astype(int)

# ===== 5. 可视化 =====
# 图 1：五级分类饼图 + 地区不良率柱状图
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
axes[0].pie(class_stats, labels=class_order, autopct="%1.2f%%", startangle=90)
axes[0].set_title("五级分类分布（笔数）")

axes[1].bar(region_stats.index, region_stats["不良率"], color="#d85a30")
axes[1].set_title("各地区不良率（%）")
axes[1].set_ylabel("不良率 %")
for i, v in enumerate(region_stats["不良率"]):
    axes[1].text(i, v + 0.03, f"{v:.2f}", ha="center")
plt.tight_layout()
plt.savefig("output/risk_overview.png", dpi=150)
plt.close()

# 图 2：逾期天数分档柱状图
plt.figure(figsize=(10, 5))
plt.bar(bucket_stats.index, bucket_stats.values, color="#378add")
plt.title("逾期天数分档分布")
plt.ylabel("笔数")
for i, v in enumerate(bucket_stats.values):
    plt.text(i, v + 10, str(v), ha="center")
plt.tight_layout()
plt.savefig("output/overdue_buckets.png", dpi=150)
plt.close()

# ===== 6. 迁徙率分析（按账龄 MOB 看五级分类分布） =====
print("\n" + "=" * 50)
print("迁徙率分析（按账龄 MOB）")
print("=" * 50)
df["loan_date"] = pd.to_datetime(df["loan_date"])
obs_date = pd.Timestamp("2025-01-01")
df["mob"] = ((obs_date - df["loan_date"]).dt.days / 30).astype(int)
df["mob_bucket"] = pd.cut(
    df["mob"], bins=[-1, 3, 6, 12, 100], labels=["0-3月", "3-6月", "6-12月", "12月+"]
)
migration = (
    df.groupby("mob_bucket", observed=True)["five_class"]
    .value_counts(normalize=True)
    .unstack()
    * 100
)
migration = migration.reindex(columns=class_order).fillna(0).round(2)
print("各账龄阶段五级分类占比（%）：")
print(migration)

fig, ax = plt.subplots(figsize=(10, 5))
mig_colors = ["#639922", "#fac775", "#ba7517", "#d85a30", "#791f1f"]
migration.plot(kind="bar", stacked=True, ax=ax, color=mig_colors)
ax.set_title("五级分类迁徙率（按账龄 MOB 阶段）")
ax.set_ylabel("占比 %")
ax.set_xlabel("账龄 MOB")
ax.legend(title="五级分类", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("output/migration_matrix.png", dpi=150)
plt.close()

# ===== 7. 输出报告 =====
report_lines = [
    "# 信贷风控指标分析报告",
    "",
    f"- 贷款总笔数：{total_loans}",
    f"- 贷款总余额：¥{total_balance:,.2f}",
    f"- 逾期率（余额口径）：{overdue_rate_balance:.2f}%",
    f"- 不良率（余额口径）：{npl_rate_balance:.2f}%",
    "",
    "## 图表",
    "- 五级分类分布 / 地区不良率：output/risk_overview.png",
    "- 逾期天数分档：output/overdue_buckets.png",
    "- 迁徙率矩阵（按账龄 MOB）：output/migration_matrix.png",
]
with open("output/report.md", "w", encoding="utf-8") as f:
    f.write("\n".join(report_lines))

print("\n分析完成，图表与报告已保存到 output/ 目录")
