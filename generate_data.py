"""
信贷风控分析 —— 模拟贷款数据生成

生成一份模拟的个人贷款数据集，用于后续风控指标计算与可视化。
数据为随机生成，仅用于演示分析流程，不涉及任何真实客户信息。
"""
import numpy as np
import pandas as pd

np.random.seed(42)

N = 10000  # 贷款笔数

# 放款日期：2023-01-01 ~ 2024-12-31 之间随机
start = pd.Timestamp("2023-01-01")
end = pd.Timestamp("2024-12-31")
loan_dates = start + pd.to_timedelta(np.random.randint(0, (end - start).days, N), unit="D")

# 放款金额：对数正态分布，集中在 5 千 ~ 30 万
loan_amount = np.round(np.random.lognormal(mean=10.5, sigma=0.8, size=N), 0)
loan_amount = np.clip(loan_amount, 3000, 500000).astype(int)

# 期限：6 / 12 / 24 / 36 个月
term_months = np.random.choice([6, 12, 24, 36], size=N, p=[0.1, 0.4, 0.3, 0.2])

# 年利率（%）
annual_rate = np.round(np.random.uniform(4.5, 15.5, N), 2)

# 借款人特征
customer_age = np.random.randint(22, 60, N)
customer_income = np.round(np.random.lognormal(mean=8.8, sigma=0.5, size=N), 0).astype(int)

# 信用评分（300-850，越高越好）
credit_score = np.clip(np.random.normal(650, 80, N).astype(int), 300, 850)

# 地区
regions = ["华东", "华南", "华北", "西南", "华中"]
region = np.random.choice(regions, size=N, p=[0.30, 0.25, 0.20, 0.10, 0.15])

# 逾期天数：逾期概率和严重程度都与账龄（MOB）相关
# 真实业务规律：贷款时间越久，逾期越容易累积、向不良迁徙
obs_date = pd.Timestamp("2025-01-01")
mob_days = (obs_date - loan_dates).days
mob = np.clip(mob_days / 30, 0, 24).astype(int)
prob_overdue = np.clip(0.03 + 0.008 * mob, 0.03, 0.22)
is_overdue = np.random.rand(N) < prob_overdue
overdue_days = np.zeros(N, dtype=int)
overdue_idx = np.where(is_overdue)[0]
mob_overdue = mob[overdue_idx]
overdue_days[overdue_idx] = np.clip(
    np.random.normal(loc=mob_overdue * 8, scale=25, size=len(overdue_idx)).astype(int),
    1, 365
)

# 五级分类（按逾期天数）
def classify(days):
    if days <= 0:
        return "正常"
    elif days <= 30:
        return "关注"
    elif days <= 90:
        return "次级"
    elif days <= 180:
        return "可疑"
    else:
        return "损失"


five_class = [classify(d) for d in overdue_days]

# 贷款余额 = 放款金额 * 剩余比例（已还部分后剩余）
remain_ratio = np.random.uniform(0.5, 1.0, N)
balance = np.round(loan_amount * remain_ratio, 2)

df = pd.DataFrame(
    {
        "loan_id": [f"LN{i:07d}" for i in range(1, N + 1)],
        "loan_date": loan_dates,
        "loan_amount": loan_amount,
        "term_months": term_months,
        "annual_rate": annual_rate,
        "customer_age": customer_age,
        "customer_income": customer_income,
        "credit_score": credit_score,
        "region": region,
        "overdue_days": overdue_days,
        "five_class": five_class,
        "balance": balance,
    }
)

df.to_csv("loan_data.csv", index=False, encoding="utf-8-sig")
print(f"已生成模拟贷款数据：loan_data.csv，共 {len(df)} 笔")
print(df.head())
