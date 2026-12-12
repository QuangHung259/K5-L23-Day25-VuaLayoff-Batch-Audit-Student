# Báo cáo nhóm · Day 25

- **Mã nhóm và level:** `VuaLayoff` · `K5-L23`
- **Seed rút mẫu QC:** `random.seed("VuaLayoff")`
- **Phân công:** Xem chi tiết MSSV, mã vai (`P1`–`P4`), chia máy CVAT và 3 vòng đổi lô trong [TEAM.md](../../TEAM.md).

## Bảng tổng hợp 6 lô

| Lô | Chẩn đoán ban đầu | Phép sửa giữ lại (`fix_log.csv`) | Kết quả sau sửa (`batch_report_sau_sua.json`) | Kết quả QC (`qc.csv`) | Quyết định (`diagnosis.json`) | Nguyên nhân gốc |
| --- | --- | --- | --- | --- | --- | --- |
| `lo1` | `L-XY`: `Car (−0,26; +0,23)`, `Cyclist (−0,16; +0,34)`, `Ped (−0,18; +0,28) m`; Car gần chứa `63%` điểm | `--dx -0.35 --dy 0.4` (`220` box → `lo1_fixed.json`) | Độ lệch còn `≤ 0,06 m` cả 3 class, Car gần `94%` điểm, hết cờ | P1 đã chấm `10/10` box (`7` OK, `3` `E2` `chinh`, `0` `nang`) | **Release** | cảm biến |
| `lo2` | `L-NONE`: không quy tắc vượt ngưỡng (`Truck` `n=7 < 12`) | Không sửa | Sạch (`L-NONE`) | P1 đã chấm `9/9` box (`7` OK, `1` `E7` `chinh`, `1` `E2` `chinh`, `0` `nang`) | **Release** | — |
| `lo3` | `L-YAW`: `7/10` (`70%`) cặp Cyclist–Car song song ngược chiều; mẫu nhỏ, chưa xác nhận camera | Chưa sửa | Còn cờ `L-YAW` (`7/10`) | P2 đã chấm `11/11` box | **Hold** | model |
| `lo4` | `L-SIZE`: `Car` (`n=135`) co nhỏ `3,54 × 1,49 × 1,27 m` (`0%` Bảng 4.3), Car gần chứa `41%` điểm | `--class Car --scale 1.16 --keep-base` (`135` box → `lo4_fixed.json`) | `Car` `4,11 × 1,72 × 1,48 m` (`53%` Bảng 4.3), Car gần `96%` điểm, đáy `0,092 m`, hết cờ | P2 đã chấm `10/10` box (`lo3+lo4`: `16` OK, `5` lỗi: `E1×2`, `E2×2`, `E7×1`) | **Release** | model |
| `lo5` | `L-NONE` trên class đủ mẫu (`Pedestrian` `n=10` lệch Z lẻ); có `5` ego ghost Car | Xóa `5` ego ghost Car (`182 → 177` box → `lo5_fixed.json`) | Vẫn `L-NONE`, `0` ego ghost | P3 đã chấm `11/11` box (`6` OK, `3` `E2`, `1` `E6`, `1` `E7` đều `chinh`, `0` `nang`) | **Release** | — |
| `lo6` | `L-Z`: `Car` `+0,518 m` (`74%`), `Cyclist` `+0,555 m` (`68%`); có `7` ego ghost Car | `--dz -0.45` (`192` box) + xóa `7` ego ghost Car (`→ 185` box, `lo6_fixed.json`) | `Car` `+0,068 m` (`15%`), `Cyclist` `+0,105 m` (`39%`), hết cờ `L-Z` | P4 đã chấm `9/9` box (`7` OK, `2` `E2` `chinh`, `0` `nang`) | **Release** | cảm biến |

## Dẫn chứng trong thư mục bài nộp

- Kế hoạch & ngân sách 40 lượt: [ket-qua/audit_plan.md](../../ket-qua/audit_plan.md)
- Báo cáo T1 pre-label: [ket-qua/prelabel_report.md](../../ket-qua/prelabel_report.md)
- Script & báo cáo trước/sau sửa: [src/batch_checks.py](../../src/batch_checks.py), [ket-qua/batch_report.json](../../ket-qua/batch_report.json), [ket-qua/batch_report_sau_sua.json](../../ket-qua/batch_report_sau_sua.json), [ket-qua/flags.csv](../../ket-qua/flags.csv), [ket-qua/script_note.md](../../ket-qua/script_note.md)
- Tệp đã sửa & nhật ký: [ket-qua/lo1_fixed.json](../../ket-qua/lo1_fixed.json), [ket-qua/lo4_fixed.json](../../ket-qua/lo4_fixed.json), [ket-qua/lo5_fixed.json](../../ket-qua/lo5_fixed.json), [ket-qua/lo6_fixed.json](../../ket-qua/lo6_fixed.json), [ket-qua/audit_log.csv](../../ket-qua/audit_log.csv), [ket-qua/fix_log.csv](../../ket-qua/fix_log.csv)
- Báo cáo lỗi model & 3 phiếu lỗi: [ket-qua/model_defect_report.md](../../ket-qua/model_defect_report.md), [TK-1.md](../../ket-qua/tickets/TK-1.md) (`lo1 L-XY`), [TK-2.md](../../ket-qua/tickets/TK-2.md) (`lo4 L-SIZE`), [TK-3.md](../../ket-qua/tickets/TK-3.md) (`lo6 L-Z`)
- QC & phán quyết: [ket-qua/qc.csv](../../ket-qua/qc.csv), [ket-qua/decision.md](../../ket-qua/decision.md), [ket-qua/diagnosis.json](../../ket-qua/diagnosis.json)
- Báo cáo cá nhân của 4 thành viên trong [report/team/](.)

## Kết luận sau phản biện và điều nhóm bỏ sót

- **Điểm mạnh:** Script bắt chính xác 3 lỗi cả lô rõ ràng (`lo1 L-XY`, `lo4 L-SIZE`, `lo6 L-Z`), tránh được báo nhầm ở `lo2` và `lo5` nhờ chuyển sang `ctx.ground_z`, nâng ngưỡng `0,35 m`, thêm `≥ 60%` cùng chiều và `MIN_N = 12`.
- **Điều nhóm bỏ sót / giới hạn của script:**
  1. Script chỉ đo hình học LiDAR nên bỏ sót các **ego ghost Car** (`< 1,5 m` quanh cảm biến, có ở mọi lô: `1–7` box/lô) vì box vẫn có kích thước hợp lệ và nhiều điểm; chỉ phát hiện khi soi trực tiếp và đã xóa ở `lo5_fixed.json`, `lo6_fixed.json`.
  2. Script không có quy tắc kiểm hướng `yaw` cho `Car` nên QC ở `lo4` phát hiện thêm `2` ca `E1` Car lệch hướng.
  3. Lô `lo3` (`L-YAW`: `7/10` cặp Cyclist–Car song song ngược chiều) cần đối chiếu ảnh camera trước khi quyết định sửa nên nhóm giữ **Hold** tại `lock-d25`. *(Cập nhật kết luận cuối / tham chiếu `ket-qua/verdict_revised.json` sau phản biện nếu có.)*
