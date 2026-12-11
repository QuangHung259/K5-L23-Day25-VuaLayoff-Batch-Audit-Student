# TEAM · Day 25

- Mã nhóm: VuaLayoff
- Lớp: K5-L23

Mỗi người có một mã vai `P1` … `P5`; dùng đúng mã này trong mọi nhật ký. T4 có 3 vòng, sau mỗi vòng lô chuyển sang người kế tiếp, nên mỗi lô qua 3 người. `lo1` … `lo6` trong bảng là 6 lô; số lô trong ô là lô bạn phụ trách ở vòng đó.

## Thành viên

Mỗi người một dòng. Giữ nguyên cột MSSV vì `labkit` đối chiếu cột này với tên tệp báo cáo cá nhân (dùng phần số của mã học viên `2A...` để khớp định dạng số của `labkit`).

| MSSV | Họ và tên | Mã vai | Phần việc |
| --- | --- | --- | --- |
| 202603297 | Nguyễn Công Bảo Long (2A202603297) | P1 | Trưởng nhóm, phụ trách hướng dẫn: kế hoạch, luật quyết định, nguyên nhân gốc, `diagnosis.json`; nhắc giờ, đổi vòng, tag; máy giữ task lo1, lo2 |
| 202603259 | Phạm Võ Quang Hưng (2A202603259) | P2 | Phụ trách script: `batch_checks.py`, `fix_lot.py`, `script_note.md`; máy chung (đủ 6 lô); máy giữ task lo3, lo4 |
| 202603260 | Bùi Quốc Bình (2A202603260) | P3 | Phụ trách nhật ký: `audit_log.csv`, `fix_log.csv`, ngân sách 40 lượt, `model_defect_report.md`, phiếu lỗi; máy giữ task lo5 |
| 202603236 | Nguyễn Thị Ngọc (2A202603236) | P4 | Phụ trách QC: rút mẫu seed `VuaLayoff`, `qc.csv`, `decision.md`; máy giữ task lo6 |

## Chia vòng

**Nhóm 3 người**

| Vòng | P1 | P2 | P3 |
| --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5, lo6 |
| 2 · Mở box và sửa | lo5, lo6 | lo1, lo2 | lo3, lo4 |
| 3 · Xác minh sau sửa | lo3, lo4 | lo5, lo6 | lo1, lo2 |

**Nhóm 4 người**

| Vòng | P1 | P2 | P3 | P4 |
| --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3, lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3, lo4 |

**Nhóm 5 người**

| Vòng | P1 | P2 | P3 | P4 | P5 |
| --- | --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3 | lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3 | lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3 | lo4 |

| Vai trò | Thành viên |
| --- | --- |
| Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc | P1 · Long |
| Phụ trách script: `batch_checks.py`, `fix_lot.py` | P2 · Hưng |
| Phụ trách nhật ký: nhật ký mở box và sửa, ngân sách, báo cáo lỗi model, phiếu lỗi | P3 · Bình |
| Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md` | P4 · Ngọc |
| Thành viên thứ 5: nhắc giờ, đổi vòng, tên tệp, slide | Không có, P1 · Long nhận |

**Máy giữ task CVAT:** P1 lo1, lo2 · P2 lo3, lo4 (máy chung, đủ 6 lô) · P3 lo5 · P4 lo6.

Làm lô nào thì ngồi máy giữ task của lô đó; máy chung giữ đủ 6 lô (xem [RULES](RULES.md)). Mỗi người ghi một quyết định mình đã đổi sau khi mở box, đưa vào slide 4.
