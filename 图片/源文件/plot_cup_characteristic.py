"""Plot suction-cup lifting force vs vacuum from manufacturer data."""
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

D_EFF = 0.050                      # m, nominal lip diameter
A_EFF = np.pi * (D_EFF / 2) ** 2   # m^2
p_lin = np.linspace(0, 95, 200)
f_theory = A_EFF * p_lin * 1e3     # N

fig, ax = plt.subplots(figsize=(3.35, 2.55))
ax.plot(p_lin, f_theory, color="#7F7F7F", lw=1.1, ls=(0, (6, 3)),
        label="理论值 $p\\cdot A$（Ø50 有效面积）")
ax.plot(P, VERT, color="#1F4E79", lw=1.6, marker="o", ms=4.5,
        label="厂家额定吸力（垂直）")
ax.plot(P, PARA, color="#C55A11", lw=1.4, marker="s", ms=4,
        ls="--", label="厂家额定吸力（平行/剪切）")

OFFSETS = [(8, -14), (0, 7), (0, 7)]
for x, y, off in zip(P, VERT, OFFSETS):
    ax.annotate("%.1f N" % y, (x, y), textcoords="offset points",
                xytext=off, ha="center", fontsize=7.5, color="#1F4E79")

ax.set_xlim(0, 95)
ax.set_ylim(0, 200)
ax.set_xticks(np.arange(0, 91, 15))
ax.set_yticks(np.arange(0, 201, 40))
ax.set_xlabel("真空度 $|p|$ / kPa", fontsize=9)
ax.set_ylabel("单足吸力 $F$ / N", fontsize=9)
ax.tick_params(labelsize=8)
ax.grid(True, ls=":", lw=0.6, color="#BFBFBF")
ax.legend(fontsize=7, loc="upper left", frameon=False, handlelength=2.4)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout(pad=0.3)

out_png = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "素材原始", "3-24_吸盘", "3-26_吸盘_特性.png")
out_svg = os.path.join(os.path.dirname(os.path.abspath(__file__)), "3-26_吸盘_特性.svg")
fig.savefig(out_png, dpi=600)
fig.savefig(out_svg)
print(out_png)
