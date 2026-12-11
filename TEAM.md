# TEAM · Day 25

- Mã nhóm: VuaLayoff
- Lớp: K5-L23

Mỗi người có một mã vai `P1` … `P5`; dùng đúng mã này trong mọi nhật ký. T4 có 3 vòng, sau mỗi vòng lô chuyển sang người kế tiếp, nên mỗi lô qua 3 người. `lo1` … `lo6` trong bảng là 6 lô; số lô trong ô là lô bạn phụ trách ở vòng đó.

## Thành viên

Mỗi người một dòng. Giữ nguyên cột MSSV vì `labkit` đối chiếu cột này với tên tệp báo cáo cá nhân (dùng phần số của mã học viên `2A...` để khớp định dạng số của `labkit`).

| MSSV | Họ và tên | Mã vai | Phần việc |
| --- | --- | --- | --- |
| 202603297 | Nguyễn Công Bảo Long (2A202603297) | P1 | Trưởng nhóm: `audit_plan.md`, duyệt ngưỡng, `TK-3.md`, `diagnosis.json`, task CVAT `lo1, lo2`, khóa `lock-d25` & `submit-d25`, slide 1 & 5, trình bày chính |
| 202603259 | Phạm Võ Quang Hưng (2A202603259) | P2 | Máy chung & script: `batch_checks.py`, `fix_lot.py`, `script_note.md`, `batch_report*.json`, `lo*_fixed.json`, `TK-2.md`, task CVAT `lo3, lo4`, slide 3 |
| 202603260 | Bùi Quốc Bình (2A202603260) | P3 | Nhật ký & ngân sách: `prelabel_report.md`, `audit_log.csv` (≤ 40 lượt), `fix_log.csv`, `model_defect_report.md`, `TK-1.md`, task CVAT `lo5`, slide 2 |
| 202603236 | Nguyễn Thị Ngọc (2A202603236) | P4 | QC & quyết định: rút mẫu `qc.csv` (seed `VuaLayoff`, ≥ 60 box), `decision.md`, `TEAM.md`, task CVAT `lo6`, slide 4 & ghép `present.pdf` |

## Chia vòng

**Nhóm 4 người**

| Vòng | P1 | P2 | P3 | P4 |
| --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3, lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3, lo4 |

| Vai trò | Thành viên |
| --- | --- |
| Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc | P1 · Nguyễn Công Bảo Long |
| Phụ trách script: `batch_checks.py`, `fix_lot.py` | P2 · Phạm Võ Quang Hưng |
| Phụ trách nhật ký: nhật ký mở box và sửa, ngân sách, báo cáo lỗi model, phiếu lỗi | P3 · Bùi Quốc Bình |
| Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md` | P4 · Nguyễn Thị Ngọc |
| Thành viên thứ 5: nhắc giờ, đổi vòng, tên tệp, slide | P1 · Nguyễn Công Bảo Long (kiêm nhiệm) |

Làm lô nào thì ngồi máy giữ task của lô đó; máy chung (P2) giữ đủ 6 lô (xem [RULES](RULES.md)). Mỗi người ghi một quyết định mình đã đổi sau khi mở box, đưa vào slide 4.
