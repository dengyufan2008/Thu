import pandas as pd
import matplotlib.pyplot as plt

# 读取 Excel 文件
# 跳过前两行说明，从第三行开始读取数据
df = pd.read_excel(
    "数据处理10-2.xlsx",
    header=None,
    skiprows=2,
    usecols=[0, 1],
    names=["行程", "载荷"]
)

# 去除无效数据
df = df.dropna()

# 设置画布
plt.figure(figsize=(10, 6), dpi=150)

# 绘制散点
plt.scatter(
    df["行程"],
    df["载荷"],
    s=5,
    alpha=0.5,
    label="Experimental Data"
)

# 绘制连接曲线
plt.plot(
    df["行程"],
    df["载荷"],
    linewidth=0.8,
    alpha=0.7,
    label="Load-Displacement Curve"
)

# 设置坐标轴和标题
plt.xlabel("Displacement (mm)", fontsize=12)
plt.ylabel("Load (N)", fontsize=12)
plt.title("Load-Displacement Curve", fontsize=14)

# 网格和图例
plt.grid(alpha=0.3)
plt.legend()

# 自动调整布局
plt.tight_layout()

# 保存图片
plt.savefig("load_displacement.png", dpi=300)

# 显示图片
plt.show()
