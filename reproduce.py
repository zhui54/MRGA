"""Offline MRGA results audit. Python 3.10+, no board or third-party packages."""
import csv
import hashlib
import math
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
FPS = 60
SLOTS = 4 * 1650 * 750
CAP = 4 * 74.25
LIMIT = CAP / 2


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rows(name):
    with (DATA / (name + ".csv")).open(encoding="ascii", newline="") as stream:
        return list(csv.DictReader(stream))


def integrity():
    expected = {}
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        digest, path = line.split("  ", 1)
        expected[path] = digest
    files = {p.relative_to(ROOT).as_posix(): p for p in DATA.glob("*.csv")}
    require(files.keys() == expected.keys(), "Missing or unexpected data file")
    for name, path in files.items():
        require(hashlib.sha256(path.read_bytes()).hexdigest() == expected[name],
                "Data checksum failed: " + name)


def geometry():
    cases = rows("geometry")
    require([c["case"] for c in cases] == [f"G{i:02}" for i in range(1, 11)], "Geometry IDs")
    x = [float(c["active_pct"]) for c in cases]
    y = [float(c["reported_mmul_s"]) for c in cases]
    for c, rate in zip(cases, y):
        require(abs(int(c["issues"]) * FPS / 1e6 - rate) < 0.000501, c["case"])
    mx, my = mean(x), mean(y)
    b = sum((i-mx)*(j-my) for i, j in zip(x, y)) / sum((i-mx)**2 for i in x)
    a = my - b*mx
    r2 = 1 - sum((a+b*i-j)**2 for i, j in zip(x, y)) / sum((j-my)**2 for j in y)
    cross = (LIMIT-a)/b
    print(f"Fit (x in %): {a:.3f} {b:+.3f} x, R2={r2:.6f}, crossover={cross:.2f}%")
    print(f"Ideal crossover: {100*(CAP-LIMIT)/(4*1280*720*FPS/1e6):.2f}%")
    require(round(cross, 2) == 66.33 and round(r2, 6) == 0.999948, "Fit")
    return x, y, a, b


def timing():
    records = rows("timing")
    targets = dict(A=6, B=4, D=0, E=0, F=0, C_v2=6, R5_v2=5)
    require(len(records) == 42, "Timing row count")
    for design, expected in targets.items():
        trials = [r for r in records if r["design"] == design]
        require({r["config"] for r in trials} == {f"p{i}r{j}" for i in range(3) for j in range(2)}, design)
        passed = sum(float(r["slack_ns"]) >= 0 and int(r["violations"]) == 0 for r in trials)
        require(passed == expected, design + " closure")
        f = [float(r["fast_mhz" if design == "F" else "pixel_mhz"]) for r in trials]
        cfg = "p1r1" if design == "R5_v2" else "p0r1"
        rep = next(r for r in trials if r["config"] == cfg)
        print(f"{design:6} {passed}/6  {min(f):.3f}..{max(f):.3f} MHz  {cfg}: "
              f"{rep['cls']} CLS ({100*int(rep['cls'])/4320:.1f}%), {rep['slack_ns']} ns")
    ab = rows("ablation")
    require(len(ab) == 7, "Ablation row count")
    for r in ab:
        require((float(r["slack_ns"]) < 0) == (int(r["setup_violations"]) > 0), r["case"])
    print("Ablation setup failures:", [(r["case"], r["setup_violations"]) for r in ab
                                        if int(r["setup_violations"])])
    return records


def simulation():
    tests = rows("validation")
    require(len(tests) == 22 and len({r["case"] for r in tests}) == 22, "Validation cases")
    for r in tests + rows("static"):
        require(all(int(r[k]) == 0 for k in ("errors", "duplicates", "drops")), str(r))
    for r in tests:
        require(all(r["idle"+b] == r["loaded"+b] for b in ("32", "64")), r["case"])
    count = sum(int(r["checked"]) for r in tests)
    require(count == 63274440, "Product count")
    print(f"Simulation: {count:,} checked products, {len(tests)} matching hash pairs per width")
    for r in rows("workload"):
        rate = int(r["products"])*74.25/int(r["cycles"])
        print(f"W1 {r['design']}: {rate:.3f} MMul/s (simulation)")
    scenes = {r["scene"]: r for r in rows("static") if r["design"] == "C"}
    require(scenes["S1"]["pixel_hash"] == scenes["S3"]["pixel_hash"], "Static render hash")
    rate = int(scenes["S3"]["issues"])*FPS/1e6
    print(f"Static C S3: {rate:.3f} MMul/s, {100*(rate/LIMIT-1):.2f}% above one-block ceiling")


def dynamic():
    trials = rows("dynamic")
    board = []
    require([(r["source"], int(r["trial"])) for r in trials] ==
            [("rtl", 1), ("board", 1), ("board", 2), ("board", 3)], "Trial IDs")
    for r in trials:
        frames, render, used, lost, returned = (int(r[k]) for k in
            ("frames", "render", "issues", "unused", "returned"))
        require(frames == (2 if r["source"] == "rtl" else 720), "Window")
        require(render+used+lost == SLOTS*frames and lost == 12 and used == returned
                and used % 4 == 0, "Slot or return mismatch")
        require(all(r[f"obs{i}"] == r[f"ref{i}"] for i in range(4)), "Archived MISR mismatch")
        rate = used*FPS/frames/1e6
        print(f"{r['source']} {r['trial']}: {rate:.3f} MMul/s, "
              f"{100*used/(used+lost):.7f}% idle reclaimed, 4/4 archived signatures agree")
        if r["source"] == "board":
            board.append(rate)
    require(round(mean(board), 3) == 179.798, "Board average")
    return mean(board)


def power(rate):
    records = rows("power")
    require(len(records) == 12, "Meter record count")
    watts = {}
    for mode in ("A", "B", "R5_idle", "R5_S3"):
        group = [r for r in records if r["mode"] == mode]
        require(sorted(r["trial"] for r in group) == ["1", "2", "3"], mode)
        mw = [float(r["volts"])*int(r["milliamps"]) for r in group]
        watts[mode] = mean(mw)/1000
        print(f"{mode}: {mean(mw):.1f} mW")
    print(f"Board mean: {rate:.3f} MMul/s, {rate/watts['R5_S3']:.1f} MMul/s/W")


def rounding():
    # Independent host experiment with Q14 rotation coefficients.
    matrix = [(9829,-12671,3357), (11188,5923,-10400), (6830,8531,12207)]
    points = [tuple(int(r[k]) for k in "xyz") for r in rows("points")]
    require(len(points) == 1000, "Point count")
    result = {}
    for row, bits in zip(rows("rounding"), [-1, 0, 1, 2, 3], strict=True):
        errors = []
        for point in points:
            norm = sum(x*x for x in point)
            if norm <= 10000:
                continue
            sums = [sum(a*b for a, b in zip(axis, point)) for axis in matrix]
            out = [x//16384 if bits < 0 else round(x/2**(14-bits))/2**bits for x in sums]
            errors.append(abs(math.sqrt(sum(x*x for x in out)/norm)-1))
        count = sum(e >= 0.0003 for e in errors)
        require(count == int(row["outliers"]) and math.isclose(max(errors), float(row["peak_error"]),
                abs_tol=1e-12), row["method"])
        result[row["method"]] = count
        print(f"{row['method']}: {count} outliers, peak={max(errors):.6g}")
    return result


if __name__ == "__main__":
    integrity()
    geometry()
    timing()
    simulation()
    power(dynamic())
    rounding()
    print("PASS: archived data checks and host rounding experiment")
