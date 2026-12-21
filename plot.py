"""Optional: redraw the numerical results. No network or display required."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reproduce import ROOT, integrity, geometry, timing, rounding, rows, LIMIT

integrity()
x, y, intercept, slope = geometry()
runs = timing()
counts = rounding()
out = ROOT / "output"
out.mkdir(exist_ok=True)
blue, green, red = "#125e96", "#007661", "#ba481e"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})


def plot(title, ylabel):
    fig, ax = plt.subplots(figsize=(7, 3.9), layout="constrained")
    ax.set_title(title, loc="left", weight="bold", pad=14)
    ax.set_ylabel(ylabel)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#dddfe4", lw=0.6)
    return fig, ax


def save(fig, name):
    fig.savefig(out / (name + ".png"), dpi=180)
    plt.close(fig)


fig, ax = plot("Background capacity during rendering", "MMul/s")
ax.plot([0, 85], [intercept, intercept + 85*slope], color=blue, label="OLS fit")
ax.scatter(x, y, color=blue, edgecolors="white", zorder=3, label="RTL simulation")
ax.axhline(LIMIT, ls="--", color=red, label="One dedicated DSP")
cross = (LIMIT-intercept)/slope
ax.axvline(cross, ls=":", color=red)
ax.text(cross-2, 115, f"{cross:.2f}%", color=red, ha="right")
ax.set_xlabel("Active shadow occupancy (%)")
ax.legend(frameon=False)
save(fig, "geometry")

fig, ax = plot("Timing closure across six configurations", "Reported slack (ns)")
labels = list(dict.fromkeys(r["design"] for r in runs))
for i, label in enumerate(labels):
    group = [r for r in runs if r["design"] == label]
    for j, r in enumerate(group):
        v = float(r["slack_ns"])
        ax.scatter(i+(j-2.5)*0.085, v, c=green if v >= 0 else red, s=25)
ax.set_xticks(range(len(labels)), labels)
ax.axhline(0, color="#555555", lw=0.8)
ax.set_yscale("symlog", linthresh=0.1)
ticks = [-10, -1, -0.1, 0, 0.1, 0.3]
ax.set_yticks(ticks, [str(v) for v in ticks])
ax.set_xlabel("Design (symmetric log scale on vertical axis)")
save(fig, "timing")

fig, ax = plot("Rotation norm error in 1,000 test points", "Errors at or above 0.0003")
ax.bar_label(ax.bar(counts.keys(), counts.values(), color=blue), padding=3)
ax.set_ylim(0, 110)
ax.set_xlabel("Rounding mode and retained fractional bits")
save(fig, "rounding")

fig, ax = plot("USB input power with dynamic shadows", "Board input (mW)")
for i, label in enumerate(["A", "B", "R5_idle", "R5_S3"]):
    readings = [float(r["volts"])*int(r["milliamps"]) for r in rows("power") if r["mode"] == label]
    avg = sum(readings)/len(readings)
    ax.bar(i, avg, color="#c4e2f6", width=.6)
    ax.scatter([i-.14, i, i+.14], readings, color=blue, zorder=3)
    ax.text(i, max(readings)+65, f"{avg:.1f}", ha="center")
ax.set_xticks(range(4), ["A", "B", "R5 idle", "R5 S3"])
ax.set_ylim(0, 1550)
ax.set_xlabel("Bars show means. Dots show three manual readings per state.")
save(fig, "power")
print("Saved four charts in output/")
