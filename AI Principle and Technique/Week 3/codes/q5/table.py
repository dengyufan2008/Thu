import re
import matplotlib.pyplot as plt
import numpy as np
import os

with open("output.txt", "r", encoding="utf-8") as f:
    log_text = f.read()

q52_epochs, q52_train_err, q52_val_err = [], [], []
q53_b_list, q53_b_val_err = [], []
q53_epochs, q53_train_err, q53_val_err = [], [], []
q55_epochs, q55_train_err, q55_val_err = [], [], []

lines = log_text.strip().split("\n")
for line in lines:
    if line.startswith("[Q5.2] Epoch"):
        match = re.search(r"Epoch (\d+) \|.*train err ([\d.]+) \|.*val err ([\d.]+)", line)
        if match:
            q52_epochs.append(int(match.group(1)))
            q52_train_err.append(float(match.group(2)))
            q52_val_err.append(float(match.group(3)))
            
    elif line.startswith("[Q5.3] b="):
        match = re.search(r"b=([\d.]+) \| final val err ([\d.]+)", line)
        if match:
            q53_b_list.append(float(match.group(1)))
            q53_b_val_err.append(float(match.group(2)))
            
    elif line.startswith("[Q5.3] Epoch"):
        match = re.search(r"Epoch (\d+) \|.*train err ([\d.]+) \|.*val err ([\d.]+)", line)
        if match:
            q53_epochs.append(int(match.group(1)))
            q53_train_err.append(float(match.group(2)))
            q53_val_err.append(float(match.group(3)))
            
    elif line.startswith("Epoch") and "Train Loss" in line:
        match = re.search(r"Epoch (\d+) \|.*Train Err ([\d.]+) \|.*Val Err ([\d.]+)", line)
        if match:
            q55_epochs.append(int(match.group(1)))
            q55_train_err.append(float(match.group(2)))
            q55_val_err.append(float(match.group(3)))

plt.rcParams.update({'font.size': 11})

fig, axs = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Homework 5: Overfitting and Zero Training Loss Analysis', fontsize=16, fontweight='bold')

ax1 = axs[0, 0]
ax1.plot(q52_epochs, q52_train_err, label='Train Error', color='tab:blue', linewidth=2)
ax1.plot(q52_epochs, q52_val_err, label='Val Error', color='tab:orange', linewidth=2)
ax1.set_title('Q5.2: MLP Train & Val Error (Standard CE)')
ax1.set_xlabel('Epoch')
ax1.set_ylabel('Classification Error')
ax1.legend()
ax1.grid(True, linestyle='--', alpha=0.6)

ax2 = axs[0, 1]
ax2.plot(q53_b_list, q53_b_val_err, marker='o', linestyle='-', color='tab:red', linewidth=2)
best_idx = np.argmin(q53_b_val_err)
best_b = q53_b_list[best_idx]
best_err = q53_b_val_err[best_idx]
ax2.scatter(best_b, best_err, color='black', zorder=5, s=80, label=f'Optimal b={best_b}')
ax2.set_title('Q5.3: Validation Error vs. b (Hyperparameter Search)')
ax2.set_xlabel('b value')
ax2.set_ylabel('Final Val Error')
ax2.legend()
ax2.grid(True, linestyle='--', alpha=0.6)

ax3 = axs[1, 0]
ax3.plot(q55_epochs, q55_train_err, label='Train Error', color='tab:green', linewidth=2)
ax3.plot(q55_epochs, q55_val_err, label='Val Error', color='tab:purple', linewidth=2)
ax3.set_title('Q5.5: CNN Train & Val Error')
ax3.set_xlabel('Epoch')
ax3.set_ylabel('Classification Error')
ax3.legend()
ax3.grid(True, linestyle='--', alpha=0.6)

ax4 = axs[1, 1]
ax4.plot(q53_epochs, q53_train_err, label='Train Error (Float Loss)', color='tab:cyan', linewidth=2)
ax4.plot(q53_epochs, q53_val_err, label='Val Error (Float Loss)', color='tab:pink', linewidth=2)
ax4.set_title(f'Q5.3: MLP Train & Val Error (Loss = |CE - {best_b}| + {best_b})')
ax4.set_xlabel('Epoch')
ax4.set_ylabel('Classification Error')
ax4.legend()
ax4.grid(True, linestyle='--', alpha=0.6)

plt.tight_layout()
plt.subplots_adjust(top=0.92)
plt.savefig('hw5_plots.pdf', bbox_inches='tight')
plt.savefig('hw5_plots.png', dpi=300, bbox_inches='tight')
plt.show()
