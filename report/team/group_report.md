# Báo cáo nhóm · Day 25

- **Mã nhóm và level:** `VuaLayoff` · `K5-L23`
- **Seed rút mẫu QC:** `random.seed("VuaLayoff")`
- **Phân công:** Xem chi tiết MSSV, mã vai (`P1`–`P4`), chia máy và 3 vòng đổi lô trong [TEAM.md](../../TEAM.md).

## Bảng tổng hợp 6 lô

| Lô | Chẩn đoán ban đầu | Phép sửa giữ lại | Kết quả sau sửa (script) | Kết quả QC | Quyết định (`lock-d25`) | Nguyên nhân gốc |
| --- | --- | --- | --- | --- | --- | --- |
| `lo1` | `L-XY` (`Car`, `Cyclist`, `Pedestrian` lệch cùng chiều `> 0,20 m`) | `--dx -0.35 --dy 0.4` (`lo1_fixed.json`) | Độ lệch còn lại `≤ 0,06 m` cả 3 class, hết cờ | *(điền từ `qc.csv`)* | **Release** | cảm biến |
| `lo2` | `L-NONE` (không quy tắc nào vượt ngưỡng; `Truck` `n=7 < 12`) | Không sửa | Sạch (`L-NONE`) | *(điền từ `qc.csv`)* | **Release** | — |
| `lo3` | `L-YAW` (`7/10 = 70%` cặp `Cyclist`–`Car` song song ngược chiều) | Chưa sửa (chờ xác nhận ảnh camera) | Còn cờ `L-YAW` (`7/10`) | *(điền từ `qc.csv`)* | **Hold** | model |
| `lo4` | `L-SIZE` (`Car` `n=135` co nhỏ: `3,54 × 1,49 × 1,27 m`, `0%` Bảng 4.3) | `--class Car --scale 1.16 --keep-base` (`lo4_fixed.json`) | `Car` đạt `4,11 × 1,72 × 1,48 m`, `53%` Bảng 4.3, đáy giữ nguyên (`0,092 m`), hết cờ | *(điền từ `qc.csv`)* | **Release** | model |
| `lo5` | `L-NONE` (`Car`/`Cyclist` bình thường; `Pedestrian` `n=10` lệch lẻ) | Không sửa | Sạch (`L-NONE`) | *(điền từ `qc.csv`)* | **Release** | — |
| `lo6` | `L-Z` (`Car` `+0,518 m` 74%, `Cyclist` `+0,555 m` 68%) | `--dz -0.45` (`lo6_fixed.json`) | `Car` còn `0,068 m` (15%), `Cyclist` còn `0,105 m` (39%), hết cờ | *(điền từ `qc.csv`)* | **Release** | cảm biến |

## Dẫn chứng trong thư mục bài nộp

- Kế hoạch & ngân sách 40 lượt: [ket-qua/audit_plan.md](../../ket-qua/audit_plan.md)
- Báo cáo script & ghi chú ngưỡng: [ket-qua/batch_report.json](../../ket-qua/batch_report.json), [ket-qua/batch_report_sau_sua.json](../../ket-qua/batch_report_sau_sua.json), [ket-qua/flags.csv](../../ket-qua/flags.csv), [ket-qua/script_note.md](../../ket-qua/script_note.md)
- Tệp đã sửa: [ket-qua/lo1_fixed.json](../../ket-qua/lo1_fixed.json), [ket-qua/lo4_fixed.json](../../ket-qua/lo4_fixed.json), [ket-qua/lo6_fixed.json](../../ket-qua/lo6_fixed.json)
- Nhật ký & báo cáo lỗi: `ket-qua/audit_log.csv`, `ket-qua/fix_log.csv`, `ket-qua/model_defect_report.md`, `ket-qua/tickets/TK-1.md`, `TK-2.md`, [TK-3.md](../../ket-qua/tickets/TK-3.md)
- QC & phán quyết: `ket-qua/qc.csv`, `ket-qua/decision.md`, [ket-qua/diagnosis.json](../../ket-qua/diagnosis.json)

## Kết luận sau phản biện và điều nhóm bỏ sót

- *(Cập nhật sau T7–T8: ghi nhận kết quả đối chiếu đáp án từ Coach, đặc biệt là phán quyết cuối của `lo3`, các lỗi lẻ hoặc điểm yếu mà script/QC bỏ sót, và tham chiếu `ket-qua/verdict_revised.json` nếu nhóm có đổi phán quyết.)*
