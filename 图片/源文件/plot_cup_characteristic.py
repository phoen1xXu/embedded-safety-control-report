"""Plot 图3-26: suction-cup lifting force vs vacuum, vendor data + design points."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["SimSun"]
plt.rcParams["font.serif"] = ["SimSun"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["mathtext.fontset"] = "stix"

# piab S.B50SF50.XXX.00 datasheet, 20/60/90 kPa
P = np.array([20.0, 60.0, 90.0])
VERT = np.array([33.0, 65.0, 82.0])
PARA = np.array([24.2, 51.2, 60.8])

# design points: (vacuum kPa, force N)
P_W, F_W = 55.0, 61.0
TH = [(26.3, 38.0), (35.0, 45.0), (65.0, 68.0)]

D_EFF = 0.050                      # m, nominal lip diameter
A_EFF = np.pi * (D_EFF / 2) ** 2   # m^2
p_lin = np.linspace(0, 70, 200)
f_theory = A_EFF * p_lin * 1e3     # N

fig, ax = plt.subplots(figsize=(3.35, 2.55))
ax.plot(p_lin, f_theory, color="#8C8C8C", lw=1.0, ls=(0, (6, 3)),
        label="理论值 $pA$")
ax.plot(P, VERT, color="#1F4E79", lw=1.6, marker="o", ms=4.5,
        label="厂家额定（垂直）")
ax.plot(P, PARA, color="#C55A11", lw=1.4, marker="s", ms=4,
        ls="--", label="厂家额定（平行/剪切）")

ax.plot([p for p, _ in TH], [f for _, f in TH], ls="none",
        marker="o", ms=4.6, mfc="white", mec="#404040", mew=0.9,
        label="设计阈值")

ax.plot([P_W], [F_W], ls="none", marker="*", ms=9, color="#C00000",
        label="工作点", zorder=8)

ax.annotate("工作点\n55 kPa / 61 N", (P_W, F_W), xytext=(64, 17),
            textcoords="data", ha="left", va="center", fontsize=7.5,
            color="#C00000", linespacing=1.35,
            arrowprops=dict(arrowstyle="-", lw=0.7, color="#C00000",
                            shrinkA=3, shrinkB=5))

ax.set_xlim(0, 95)
ax.set_ylim(0, 140)
ax.set_xticks(np.arange(0, 91, 15))
ax.set_yticks(np.arange(0, 141, 35))
ax.set_xlabel("真空度 $|p|$ / kPa", fontsize=9)
ax.set_ylabel("单足吸力 $F$ / N", fontsize=9)
ax.tick_params(labelsize=8)
ax.grid(True, ls=":", lw=0.6, color="#BFBFBF")
ax.legend(fontsize=6.5, loc="upper left", frameon=False,
          handlelength=2.0, labelspacing=0.35, borderpad=0.2)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout(pad=0.3)

out_png = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "素材原始", "3-24_吸盘", "3-26_吸盘_特性.png")
out_svg = os.path.join(os.path.dirname(os.path.abspath(__file__)), "3-26_吸盘_特性.svg")
fig.savefig(out_png, dpi=600)
fig.savefig(out_svg)
print(out_png)
