import pandas as pd
import numpy as np

# ==========================
# 1. 实验参数（自行填写）
# ==========================

l = 80.0       # 支座跨距 (mm)
b = 46.82      # 试样宽度 (mm)
h = 29.7       # 试样厚度 (mm)

# ==========================
# 2. 读取实验数据
# ==========================

df = pd.read_excel(
    "数据处理10-1(1).xlsx",
    header=None,
    skiprows=2,
    usecols=[0, 1],
    names=["行程", "载荷"]
)

df = df.dropna()

x = df["行程"].to_numpy(dtype=float)
F = df["载荷"].to_numpy(dtype=float)

# ==========================
# 3. 计算三个指标
# ==========================

# 最大载荷
Fmax = np.max(F)

# 三点弯曲强度 (MPa)
S = 3 * Fmax * l / (2 * b * h**2)

# 曲线下面积：梯形积分
# N * mm = mJ
W = np.sum(
    (F[:-1] + F[1:]) / 2 * np.diff(x)
)

# ==========================
# 4. 输出结果
# ==========================

print("=" * 35)
print("       实验数据处理结果")
print("=" * 35)

print(f"Fmax = {Fmax:.4f} N")
print(f"S    = {S:.4f} MPa")
print(f"W    = {W:.4f} mJ")

print("=" * 35)
