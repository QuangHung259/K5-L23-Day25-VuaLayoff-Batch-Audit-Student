"""Split ket-qua/qc.csv by the machine holding each CVAT task, then merge the graded parts back.

    python src/qc_split.py split ket-qua/qc.csv --data data --fixed ket-qua --out local/qc_parts
    python src/qc_split.py merge ket-qua/qc.csv local/qc_parts/*.csv

split: writes one CSV per machine with an extra pp_id column (look the box up by pp_id in CVAT)
and the reviewer column prefilled with that machine's role code. Change reviewer if someone
else looks at the box.
merge: copies reviewer, code, level, note from the parts into qc.csv, matched on lot+frame+box_id.
qc.csv keeps its own columns and lot_sha256 untouched.
"""

import argparse
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from labkit.qc_contract import FIELDS  # noqa: E402

# Machine that holds each lot's CVAT task (chia-viec, nhóm VuaLayoff).
MACHINES = {
    "P1_Long": ("P1", ("lo1", "lo2")),
    "P2_Hung": ("P2", ("lo3", "lo4")),
    "P3_Binh": ("P3", ("lo5",)),
    "P4_Ngoc": ("P4", ("lo6",)),
}
GRADED = ("reviewer", "code", "level", "note")


def read_rows(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = set(FIELDS) - set(reader.fieldnames or ())
        if missing:
            raise ValueError(f"{path}: thiếu cột {', '.join(sorted(missing))}")
        return list(reader), list(reader.fieldnames)


def key(row):
    return tuple(row[f].strip() for f in ("lot", "frame", "box_id"))


def final_file(data, fixed, lot):
    path = fixed / f"{lot}_fixed.json" if fixed else None
    return path if path and path.is_file() else data / lot / "prelabel.json"


def split(qc, data, fixed, out):
    rows, _ = read_rows(qc)
    frames = {}
    out.mkdir(parents=True, exist_ok=True)
    for name, (role, lots) in MACHINES.items():
        part = [r for r in rows if r["lot"] in lots]
        for row in part:
            lot = row["lot"]
            if lot not in frames:
                frames[lot] = json.loads(final_file(data, fixed, lot).read_text(encoding="utf-8"))["frames"]
            boxes = frames[lot].get(row["frame"], [])
            n = int(row["box_id"][1:])
            row["pp_id"] = boxes[n - 1].get("pp_id", "") if 0 < n <= len(boxes) else "?"
            row["reviewer"] = row["reviewer"].strip() or role
        path = out / f"qc_{name}.csv"
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, (*FIELDS, "pp_id"))
            writer.writeheader()
            writer.writerows(part)
        print(f"{name}: {len(part)} box ({', '.join(lots)}) -> {path}")


def merge(qc, parts):
    rows, fields = read_rows(qc)
    index = {key(r): r for r in rows}
    filled = 0
    for part in parts:
        graded, _ = read_rows(part)
        for row in graded:
            target = index.get(key(row))
            if target is None:
                print(f"Bỏ {part.name}: {key(row)} không có trong {qc}", file=sys.stderr)
                continue
            if target["lot_sha256"] != row["lot_sha256"]:
                print(f"Bỏ {part.name}: {key(row)} khác lot_sha256, rút mẫu lại?", file=sys.stderr)
                continue
            if row["code"].strip():
                for f in GRADED:
                    target[f] = row[f].strip()
                filled += 1
    with qc.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fields)
        writer.writeheader()
        writer.writerows(rows)
    empty = sum(1 for r in rows if not r["code"].strip())
    print(f"Đã gộp {filled} dòng vào {qc}; còn {empty} dòng chưa chấm.")


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("split")
    s.add_argument("qc", type=Path)
    s.add_argument("--data", type=Path, default=Path("data"))
    s.add_argument("--fixed", type=Path, default=Path("ket-qua"))
    s.add_argument("--out", type=Path, default=Path("local/qc_parts"))
    m = sub.add_parser("merge")
    m.add_argument("qc", type=Path)
    m.add_argument("parts", type=Path, nargs="+")
    args = parser.parse_args()
    try:
        if args.cmd == "split":
            split(args.qc, args.data, args.fixed, args.out)
        else:
            merge(args.qc, args.parts)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
