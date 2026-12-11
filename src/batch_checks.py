"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
The starter ships three box rules from Day 24 and ONE lot rule (median box base per class).
The other lot rules, and the thresholds, are the group's work: write them from audit_plan.md.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        pts, u, v = self.footprint(box)
        return pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


def rule_reversed(box, ctx):
    """E1 hint: a Cyclist pointing > 135° away from the nearest Car within 8 m. Needs the camera to confirm."""
    diff = cyclist_car_yaw_diff(box, ctx)
    return ["E1"] if diff is not None and diff > math.radians(135) else []


def rule_offset(box, ctx):
    """E7 hint for small objects only (Cyclist, Pedestrian): LiDAR centroid > 0.3 m from the box centre.
    Cars are skipped: their points sit on the side facing the sensor, ~0.85 m off centre even when correct."""
    if box["label"] not in ("Cyclist", "Pedestrian"):
        return []
    off = centroid_offset(box, ctx)
    return ["E7"] if off is not None and math.hypot(*off) > 0.3 else []


# ---- Shared measurements for lot rules ----

# Thresholds chosen from the spread across the six lots (see script_note.md).
MIN_N = 12            # a class needs this many boxes to raise a lot flag (lo5 Pedestrian n=10 gave a false L-Z)
GAP_SHARE = 0.6       # and this share of its boxes must sit beyond GROUND_GAP on the same side
GROUND_GAP = 0.35     # m, |median(base - ground)| per class; normal lots 0.03–0.21 (lo1 Cyclist 0.31 after XY fix)
XY_SHIFT = 0.20       # m, per-class shift of box centres vs LiDAR centroids; normal lots ≤ 0.10
YAW_REVERSED = 0.60   # share of Cyclists reversed vs a parallel Car; normal lots 0.0–0.48
YAW_MIN_PAIRS = 8
SIZE_DIMS_OUT = 2     # flag a class when ≥ 2 of its median l, w, h fall outside Table 4.3


def centroid_offset(box, ctx, min_points=15):
    """(dx, dy) world offset from box centre to the centroid of the object's LiDAR points.
    Footprint is widened 0.5 m per side so a shifted box still catches its object; ground points are cut."""
    big = dict(box, l=box["l"] + 1.0, w=box["w"] + 1.0)
    pts = ctx.points_in(big)
    ground = ctx.ground_z(box)
    if ground is not None:
        pts = pts[pts[:, 2] > ground + 0.2]
    if len(pts) < min_points:
        return None
    return float(pts[:, 0].mean() - box["x"]), float(pts[:, 1].mean() - box["y"])


def cyclist_car_yaw_diff(box, ctx, radius=8.0):
    """Absolute yaw difference (0..π) between a Cyclist and its nearest Car within radius, else None."""
    if box["label"] != "Cyclist":
        return None
    cars = [o for o in ctx.neighbors(box, radius) if o["label"] == "Car"]
    if not cars:
        return None
    car = min(cars, key=lambda o: math.hypot(o["x"] - box["x"], o["y"] - box["y"]))
    return abs((box["yaw"] - car["yaw"] + math.pi) % math.tau - math.pi)


def by_class(lot):
    groups = {}
    for b in lot:
        groups.setdefault(b["label"], []).append(b)
    return groups


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

def batch_rule_base(lot, ctx):
    """L-Z: median gap between box base and local ground (ctx.ground_z) per class.
    Ground-relative instead of REF_BASE alone, because scenes sit at different heights
    (lo1/lo4 Cyclist base is 0.4 m above REF_BASE yet only ~0.2 m above their own ground)."""
    evidence, flagged = {}, []
    for cls, group in by_class(lot).items():
        gaps = [base(b) - g for b in group if (g := ctx.ground_z(b)) is not None]
        key = cls.lower()
        evidence[f"n_{key}"] = len(group)
        evidence[f"median_base_{key}"] = round(statistics.median(base(b) for b in group), 3)
        evidence[f"ref_base_{key}"] = REF_BASE[cls]
        if not gaps:
            continue
        gap = round(statistics.median(gaps), 3)
        share = sum(g * math.copysign(1, gap) > GROUND_GAP for g in gaps) / len(gaps)
        evidence[f"median_gap_ground_{key}"] = gap
        evidence[f"share_beyond_{key}"] = round(share, 2)
        if len(group) >= MIN_N and abs(gap) > GROUND_GAP and share >= GAP_SHARE:
            flagged.append(cls)
    if flagged:
        evidence["classes"] = flagged
        evidence["threshold_m"] = GROUND_GAP
    return {"flag": bool(flagged), "type": "L-Z" if flagged else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """L-SIZE: median l, w, h per class against Table 4.3, plus share of boxes fully inside the table."""
    evidence, flagged = {}, []
    for cls, group in by_class(lot).items():
        key = cls.lower()
        med = {k: round(statistics.median(b[k] for b in group), 3) for k in "lwh"}
        out = [k for k, (low, high) in zip("lwh", SIZES[cls]) if not low <= med[k] <= high]
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        evidence[f"n_{key}"] = len(group)
        evidence[f"median_lwh_{key}"] = [med["l"], med["w"], med["h"]]
        evidence[f"inside_table_4_3_{key}"] = round(inside / len(group), 2)
        if out:
            evidence[f"outside_{key}"] = out
        if len(group) >= MIN_N and len(out) >= SIZE_DIMS_OUT:
            flagged.append(cls)
    if flagged:
        evidence["classes"] = flagged
    return {"flag": bool(flagged), "type": "L-SIZE" if flagged else "L-NONE", "evidence": evidence}


def batch_rule_xy(lot, ctx):
    """L-XY: per class, fit offset_i = shift + a * (unit vector toward the sensor) by least squares.
    The `a` term absorbs the visible-side bias (Car ≈ 0.85 m), so `shift` is the common box displacement.
    The estimate is damped (the widened footprint misses part of a far-shifted object), so fix, re-measure
    and repeat: on lo1 the first estimate (-0.22, 0.27) left (-0.07, 0.11); (-0.35, 0.4) cleared it."""
    evidence, flagged, pooled = {}, [], []
    for cls, group in by_class(lot).items():
        rows, rhs = [], []
        for b in group:
            off = centroid_offset(b, ctx)
            r = math.hypot(b["x"], b["y"])
            if off is None or r < 1:
                continue
            ux, uy = b["x"] / r, b["y"] / r
            rows += [[1, 0, -ux], [0, 1, -uy]]
            rhs += list(off)
        n = len(rows) // 2
        if n < 5:
            continue
        sx, sy, bias = np.linalg.lstsq(np.array(rows), np.array(rhs), rcond=None)[0]
        key = cls.lower()
        evidence[f"n_{key}"] = n
        evidence[f"shift_xy_{key}"] = [round(float(sx), 3), round(float(sy), 3)]
        evidence[f"sensor_side_bias_{key}"] = round(float(bias), 3)
        if n >= MIN_N:
            pooled.append((n, sx, sy))
            if math.hypot(sx, sy) > XY_SHIFT:
                flagged.append(cls)
    if flagged:
        total = sum(n for n, _, _ in pooled)
        evidence["classes"] = flagged
        evidence["threshold_m"] = XY_SHIFT
        evidence["suggest_dx_dy"] = [round(sum(n * sx for n, sx, _ in pooled) / total, 2),
                                     round(sum(n * sy for n, _, sy in pooled) / total, 2)]
    return {"flag": bool(flagged), "type": "L-XY" if flagged else "L-NONE", "evidence": evidence}


def batch_rule_yaw(lot, ctx):
    """L-YAW signal: Cyclists that run parallel to their nearest Car (< 45° or > 135°) but point the
    opposite way. Some real cyclists ride against traffic, so a flag must be confirmed on camera."""
    diffs = [d for b in lot if (d := cyclist_car_yaw_diff(b, ctx)) is not None]
    parallel = [d for d in diffs if d < math.radians(45) or d > math.radians(135)]
    reversed_ = sum(d > math.radians(135) for d in parallel)
    share = reversed_ / len(parallel) if parallel else 0.0
    evidence = {"cyclist_with_car_8m": len(diffs),
                "reversed_over_135_all": sum(d > math.radians(135) for d in diffs),
                "parallel_pairs": len(parallel), "reversed_parallel": reversed_,
                "reversed_share": round(share, 2)}
    flag = len(parallel) >= YAW_MIN_PAIRS and share >= YAW_REVERSED
    if flag:
        evidence["threshold_share"] = YAW_REVERSED
        evidence["note"] = "dấu hiệu, cần xem ảnh camera ≥ 2 box để xác nhận"
    return {"flag": flag, "type": "L-YAW" if flag else "L-NONE", "evidence": evidence}


def batch_rule_ecode(lot, ctx):
    """Share of boxes per class carrying each E code. Evidence only, never raises a lot flag:
    E6 mostly marks far or occluded objects and E2/E3 repeat what the rules above already measure."""
    evidence = {}
    box_rules = [f for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    for cls, group in by_class(lot).items():
        counts = {}
        for b in group:
            for code in {c for f in box_rules for c in f(b, ctx)}:
                counts[code] = counts.get(code, 0) + 1
        evidence[f"rate_{cls.lower()}"] = {c: round(counts[c] / len(group), 2) for c in sorted(counts)}
    return {"flag": False, "type": "L-NONE", "evidence": evidence}


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


def run(lots):
    box_rules = [(n, f) for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table, ranges = [], [], [], []
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        for box in boxes:
            for rule_name, rule in box_rules:
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name)
                             for code in rule(box, ctx))
        entries, measured = [], {}
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            measured[rule_name] = result.get("evidence", {})
            if result.get("flag"):
                entries.append({"lot": name, "flag": True, "type": result["type"],
                                "evidence": result.get("evidence", {}), "rule": rule_name})
        # A lot without flags still carries every rule's numbers, so "L-NONE" can be defended with data.
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": measured}])
        table.extend(class_table(name, boxes))
        ranges.extend(range_table(name, boxes, ctx))
    return report, flags, table, ranges


RANGE_BINS = ((0, 15), (15, 30), (30, 50))


def range_table(name, boxes, ctx):
    """Rows for the class × distance × lot table of model_defect_report.md."""
    rows = []
    for cls in SIZES:
        for low, high in RANGE_BINS:
            group = [b for b in boxes if b["label"] == cls and low <= math.hypot(b["x"], b["y"]) < high]
            if not group:
                continue
            gaps = [base(b) - g for b in group if (g := ctx.ground_z(b)) is not None]
            npts = [len(ctx.points_in(b)) for b in group]
            scores = [b["score"] for b in group if b["score"] is not None]
            rows.append({
                "lot": name, "class": cls, "range_m": f"{low}-{high}", "n": len(group),
                "median_l": round(statistics.median(b["l"] for b in group), 2),
                "median_w": round(statistics.median(b["w"] for b in group), 2),
                "median_h": round(statistics.median(b["h"] for b in group), 2),
                "median_gap_ground": round(statistics.median(gaps), 2) if gaps else "",
                "median_points": statistics.median(npts),
                "share_lt5_points": round(sum(n < 5 for n in npts) / len(group), 2),
                "median_score": round(statistics.median(scores), 2) if scores else "",
            })
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    parser.add_argument("--range-table", type=Path, help="ghi bảng class × khoảng cách × lô ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table, ranges = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    if args.range_table and ranges:
        with args.range_table.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, list(ranges[0]))
            writer.writeheader()
            writer.writerows(ranges)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
