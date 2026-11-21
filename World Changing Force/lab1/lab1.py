import pandas as pd
import matplotlib.pyplot as plt

# 读取数据
df = pd.read_csv("10.TY_num1_testdata.csv")

# 设置画布
plt.figure(figsize=(10, 6), dpi=150)

# 绘制散点
plt.scatter(
    df["lenth"],
    df["force"],
    s=8,
    alpha=0.6,
    label="Experimental Data"
)

# 绘制连接曲线
plt.plot(
    df["lenth"],
    df["force"],
    linewidth=1,
    alpha=0.7,
    label="Force-Length Curve"
)

# 坐标轴和标题
plt.xlabel("Length", fontsize=12)
plt.ylabel("Force", fontsize=12)
plt.title("Force vs. Length", fontsize=14)

# 网格和图例
plt.grid(alpha=0.3)
plt.legend()

# 自动调整布局
plt.tight_layout()

# 保存图片
plt.savefig("force_length.png", dpi=300)

# 显示图片
plt.show()
