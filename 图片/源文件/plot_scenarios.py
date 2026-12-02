"""Draw 图1-1: three typical wall-climbing inspection scenarios (line art)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle, Arc
from matplotlib.transforms import Affine2D

plt.rcParams["font.sans-serif"] = ["SimSun"]
plt.rcParams["axes.unicode_minus"] = False

ACC = "#C55A11"
GREY = "#595959"
LIGHT = "#D9D9D9"


def robot(ax, x, y, ang=0.0, s=1.0):
    """Robot glyph; local +y points away from the wall."""
    tr = Affine2D().scale(s).rotate_deg(ang).translate(x, y) + ax.transData
    ax.add_patch(FancyBboxPatch((-0.30, -0.13), 0.60, 0.26,
                                boxstyle="round,pad=0.02,rounding_size=0.06",
                                fc="#FBE5D6", ec=ACC, lw=1.0,
                                transform=tr, zorder=6))
    ax.plot([-0.10, 0.10], [0.13, 0.13], color=ACC, lw=1.0, transform=tr, zorder=6)
    for lx in (-0.21, -0.07, 0.07, 0.21):
        ax.plot([lx, lx], [-0.13, -0.27], color=ACC, lw=1.0,
                solid_capstyle="round", transform=tr, zorder=5)
        ax.add_patch(Circle((lx, -0.30), 0.045, fc="white", ec=ACC, lw=0.8,
                            transform=tr, zorder=6))


fig, axes = plt.subplots(1, 3, figsize=(6.1, 2.15))
for ax in axes:
    ax.set_xlim(0, 4)
    ax.set_ylim(0, 4)
    ax.set_aspect("equal")
    ax.axis("off")

# (a) wind-turbine blade: curved, tapered surface
ax = axes[0]
t = np.linspace(0, 1, 120)
bx = 0.45 + 3.1 * t
by = 1.05 + 2.15 * t + 0.42 * np.sin(np.pi * t)
thick = 0.26 * (1 - 0.55 * t)
ax.fill(np.r_[bx, bx[::-1]], np.r_[by, (by - thick)[::-1]],
        color="#EDEDED", ec=GREY, lw=1.0, zorder=2)
ax.plot(bx, by, color=GREY, lw=1.0)
# blade root / tip marks
ax.plot([bx[0], bx[0]], [by[0], by[0] - thick[0]], color=GREY, lw=1.0)
ax.plot([bx[-1], bx[-1]], [by[-1], by[-1] - thick[-1]], color=GREY, lw=1.0)
i = 58
slope = np.degrees(np.arctan2(by[i + 1] - by[i - 1], bx[i + 1] - bx[i - 1]))
robot(ax, bx[i], by[i] + 0.02, ang=slope + 90, s=0.85)
ax.text(2.0, 0.30, "(a) 风机叶片", ha="center", fontsize=9)

# (b) storage tank: large cylinder wall seen from outside
ax = axes[1]
ax.add_patch(Rectangle((0.9, 0.75), 2.2, 2.55, fc="#F7F7F7", ec=GREY, lw=1.0, zorder=2))
ax.add_patch(Arc((2.0, 3.30), 2.2, 0.55, theta1=0, theta2=180, ec=GREY, lw=1.0, zorder=3))
ax.add_patch(Arc((2.0, 0.75), 2.2, 0.55, theta1=180, theta2=360, ec=GREY, lw=1.0, zorder=3))
ax.plot([0.9, 0.9], [0.75, 3.30], color=GREY, lw=1.0, zorder=3)
ax.plot([3.1, 3.1], [0.75, 3.30], color=GREY, lw=1.0, zorder=3)
for yy in (1.55, 2.35):
    ax.plot([0.9, 3.1], [yy, yy], color=LIGHT, lw=0.8, zorder=2)
robot(ax, 0.90, 2.05, ang=90, s=0.85)
ax.text(2.0, 0.30, "(b) 储罐外壁", ha="center", fontsize=9)

# (c) glass curtain wall: grid facade
ax = axes[2]
ax.add_patch(Rectangle((0.85, 0.75), 2.3, 2.75, fc="#F7F7F7", ec=GREY, lw=1.0, zorder=2))
for xx in np.linspace(0.85, 3.15, 5)[1:-1]:
    ax.plot([xx, xx], [0.75, 3.50], color=LIGHT, lw=0.9, zorder=2)
for yy in np.linspace(0.75, 3.50, 5)[1:-1]:
    ax.plot([0.85, 3.15], [yy, yy], color=LIGHT, lw=0.9, zorder=2)
robot(ax, 0.85, 2.12, ang=90, s=0.85)
ax.text(2.0, 0.30, "(c) 玻璃幕墙", ha="center", fontsize=9)

fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01, wspace=0.05)
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out_png = os.path.join(base, "素材原始", "1-1_应用场景", "1-1_应用场景.png")
os.makedirs(os.path.dirname(out_png), exist_ok=True)
fig.savefig(out_png, dpi=600)
fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "1-1_应用场景.svg"))
print(out_png)
