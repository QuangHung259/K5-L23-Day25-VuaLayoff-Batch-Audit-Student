# Báo cáo cá nhân · Day 25

- **Họ và tên:** Bùi Quốc Bình
- **Mã học viên / MSSV:** `2A202603260` (`202603260`)
- **Nhóm:** VuaLayoff (K5-L23)
- **Mã vai:** P3 · Nhật ký (`audit_log.csv`, `fix_log.csv`, ngân sách 40 lượt, `model_defect_report.md`, `TK-1.md`, `prelabel_report.md`, máy giữ task `lo5`)

## Phần việc đã thực hiện

- **T1 (`ket-qua/prelabel_report.md`):** Đối chiếu pre-label PointPillars (`r0_L1.csv`) với bản khóa Day 24 v1 (`r2_L1_K2.csv`, phần việc `L1` của P3) trên frame `s04f16` (`kept=12, edited=3, deleted=1, added=1`, công sửa `2,8`, tiết kiệm `82,5%`) và toàn bộ `6` frame `L1` (`kept=38, edited=9, deleted=17, added=4`, công sửa `13,6`, tiết kiệm `73,3%`); ghi nhận 3 box tin và 3 box không tin kèm `pp_score`. *(Phần chỉnh tay 10 box trên CVAT trực tiếp ở T1 chưa xuất CSV trên máy này.)*
- **T3 (`local/priority_boxes.md`):** Đọc `ket-qua/flags.csv` (`662` cờ) và `ket-qua/batch_report.json` để lập danh sách box ưu tiên mở theo từng lô (`lo1`–`lo6`) trong `local/`.
- **T4 (`ket-qua/audit_log.csv`, `ket-qua/fix_log.csv`):** Hoàn thiện `ket-qua/audit_log.csv` (`34/40` lượt mở `opened=Y`, dư `6` lượt dự phòng: `lo1:6, lo2:6, lo3:5, lo4:6, lo5:5, lo6:6`, khớp `diagnosis.json` và 3 vòng đổi lô `P1`–`P4`), kiểm tra qua `scripts/audit_report.py`. Kiểm tra `ket-qua/fix_log.csv` (`5` dòng phép sửa cho `lo1`, `lo4`, `lo6`, `lo5`, `lo6`).
- **T5 (`ket-qua/model_defect_report.md`):** Hoàn thiện mục **4. So với Day 24** đối chiếu hai nhóm điểm yếu của nhóm từ Day 24 (`NhomMoiNgayMotTen`) với các lỗi cả lô và lỗi chung của model ở Day 25.
- **T6 (`ket-qua/qc.csv`):** Chấm QC `11/11` box `lo5` (trên `lo5_fixed.json`, `reviewer=P3`): `6` OK, `5` lỗi `chinh` (`3` ca `E2` ở `s01f40:p24`, `s02f33:p12`, `s02f33:p19`; `1` ca `E6` ở `s04f13:p20` chỉ 3 điểm ở `23,1 m`; `1` ca `E7` ở `s04f58:p14` lệch tâm `~0,89 m`), `0` lỗi `nang`, và gộp vào `ket-qua/qc.csv`.

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Pre-label tiết kiệm công rõ rệt (`73,3%` cả `L1`, `82,5%` trên `s04f16`), nhưng vẫn phải kiểm camera/kích thước. | `s04f16` có `12/16` box giữ nguyên (nhiều box `pp_score ≥ 0,88` sát thực tế), nhưng `p15` (`pp_score=0,6747`, `14` điểm ở `49 m`) bị ngược đầu `180°` và `p16` (`pp_score=0,5209`) bị gán nhầm Car thay vì Cyclist. | Xuất CSV sau khi chỉnh 10 box trên CVAT nếu bổ sung đo T1 trực tiếp. |
| Lô của tôi ở vòng 1 (`lo5`) | `L-NONE` trên các class đủ mẫu (`Car`, `Cyclist`); có `5` ego ghost Car cần xóa. | `Car` (`n=123`) `median_gap_ground = 0,143 m`, `69%` trong Bảng 4.3, `shift_xy = (-0,060; -0,036) m`; `Cyclist` (`n=49`) `gap = 0,026 m`, `3/13` (`23%`) cặp song song ngược chiều. `Pedestrian` (`n=10 < 12`) lệch Z từ `−0,45` đến `+1,06 m`. | Hoàn tất mở box `lo5` (và `11` box `lo5` trong `qc.csv`) trên CVAT máy P3. |
| Lô của tôi ở vòng 2 (`lo3`, `lo4`) | `lo4` mắc `L-SIZE` ở `Car`; `lo3` có dấu hiệu `L-YAW` nhưng mẫu nhỏ, chưa xác nhận được bằng LiDAR. | `lo4` `Car` (`n=135`) trung vị `3,54 × 1,49 × 1,27 m` (`0%` trong Bảng 4.3), trong khi `Cyclist` vẫn bình thường (`1,90 × 0,68 × 1,77 m`, `97%`). `lo3` có `7/10` (`70%`) cặp Cyclist–Car song song ngược hướng (`flags.csv`: `s01f33:p6`, `s03f14:p17`, `s03f45:p3`). | Sửa `lo4` (`--class Car --scale 1.16 --keep-base`); `lo3` bắt buộc xem ảnh camera trên máy P2 trước khi quyết định lật yaw, tạm để **Hold**. |
| Lô của tôi ở vòng 3 (`lo1`, `lo2`) | `lo1` sau sửa `--dx -0.35 --dy 0.4` hết cờ `L-XY`; `lo2` sạch (`L-NONE`). | Trong `batch_report_sau_sua.json`, `lo1` giảm độ lệch chung về `Car (0,00; −0,06)`, `Cyclist (−0,02; +0,03)`, `Pedestrian (0,00; +0,04) m` (`≤ 0,06 m`), `Car` gần chứa `94%` điểm. `lo2` `Truck` (`n=7 < 12`) lệch `(-0,322; +0,066) m` nhưng dưới ngưỡng `MIN_N=12`. | Mở xác minh `≥ 2` box khác của `lo1`/`lo2` trên CVAT máy P1 và ghi dòng `opened=Y` vào `audit_log.csv`. |
| Một cảnh báo của script mà tôi cho là nhầm | Cảnh báo `L-Z` trên `Pedestrian lo5` (khi `MIN_N=10`) và các cờ `E2`/`E6` lẻ ở `lo5`. | `lo5` có `61` cờ `E2` và `10` cờ `E6` trong `flags.csv`; `Pedestrian` (`n=10`) lệch Z rải rác cả hai phía (`s02f33:p18` `+1,06 m`, `s01f18:p12` `−0,45 m`) do đứng trên vỉa hè cao hơn mặt đường. | Giữ ngưỡng `MIN_N = 12` và điều kiện `≥ 60%` box lệch cùng chiều; không dùng số cờ `E2`/`E6` để gắn lỗi cả lô. |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | Các box `Car` tự vẽ lên chính xe thu dữ liệu ở `lo5` (`s01f18:p16`, `s01f40:p18`, `s02f33:p17`, `s04f13:p13`, `s04f58:p11`). | Về kích thước và độ cao các box này không kích hoạt cờ `L-*` của `batch_checks.py`, nhưng tâm box nằm cách cảm biến `< 1,5 m` (chính xe ego). | P4 đã xóa `5` box này vào `lo5_fixed.json` (`182 → 177` box) và ghi nhận thành lỗi chung của model trong `model_defect_report.md`. |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:**

- Vẫn còn phân vân về **`lo3` (`L-YAW`: `7/10 = 70%`)**: mẫu cặp song song nhỏ và chưa xem ảnh camera các box bị cờ `E1` (`s01f33:p6`, `s03f14:p17`, `s03f45:p3`) nên giữ **Hold** thay vì mạo hiểm lật yaw cả lô. Ngoài ra cần gom đủ dòng mở box thực tế từ CVAT của cả 4 máy vào `ket-qua/audit_log.csv` (và điền số dòng vào `TK-1.md`, `TK-2.md`) cùng `11` box `lo5` trong `ket-qua/qc.csv` trước khi gắn tag khóa/nộp.

## Exit ticket

1. **Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   - **Lỗi một box** xuất hiện rải rác ở từng box riêng lẻ, không đồng nhất hướng hay biên độ (ví dụ `Pedestrian` ở `lo5` lệch độ cao từ `−0,45 m` đến `+1,06 m`, hay các hộp ma/box thiếu rải rác ở mọi lô). **Lỗi cả lô** là sai lệch có hệ thống lặp lại cùng chiều hoặc cùng quy luật trên phần lớn box của một hay nhiều class đủ mẫu (`n ≥ 12`), sửa được bằng một phép biến đổi chung.
   - Ví dụ xác minh được: **`L-XY` ở `lo1`** — trong `ket-qua/batch_report.json` (`batch_rule_xy`), cả 3 class đều dịch cùng hướng trên mặt bằng vượt ngưỡng `0,20 m`: `Car` `(−0,261; +0,232) m` (`n = 120`), `Cyclist` `(−0,160; +0,338) m` (`n = 69`), `Pedestrian` `(−0,176; +0,282) m` (`n = 9`), trong khi 5 lô còn lại đều `≤ 0,10 m`; với `Car` gần (`< 20 m`), box chỉ chứa `63%` điểm LiDAR (các lô sạch `95–98%`).

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   - Giữ phép sửa khi: (1) chạy lại `python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json` hết cờ ở lô đó, các chỉ số về ngang các lô sạch và không phát sinh cờ mới; (2) mở trực tiếp **ít nhất 2 box khác** (chưa mở ở vòng 2) trên CVAT ở vòng 3 thấy box khớp điểm LiDAR và ảnh camera. Nếu phép sửa làm chỉ số tệ hơn hoặc còn lệch rõ thì hoàn tác hoặc tinh chỉnh tham số rồi đo lại.
   - Ví dụ **`lo6` (`L-Z`)**: trước sửa trong `batch_report.json`, trung vị `(đáy box − ground_z)` của `Car` (`n = 128`) là **`+0,518 m`** (`74%` vượt `0,35 m`) và `Cyclist` (`n = 59`) là **`+0,555 m`** (`68%` vượt); sau phép sửa `--dz -0.45` trong `lo6_fixed.json` (`batch_report_sau_sua.json`), `Car` giảm còn **`+0,068 m`** (`15%` vượt) và `Cyclist` còn **`+0,105 m`** (`39%` vượt), hết cờ `L-Z` (tương ứng `lo1` sửa lần đầu `(−0,22; +0,27)` vẫn còn lệch `(−0,07; +0,11) m` nên đổi sang `(−0,35; +0,4)` đưa độ lệch về `≤ 0,06 m`). Xác minh bằng cách mở `≥ 2` box `Car`/`Cyclist` khác trong `lo6` để kiểm tra đáy box chạm đúng mặt đất `ground_z`.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   - Vì ngưỡng QC yêu cầu tối thiểu `8` box trong bán kính `50 m` mỗi lô (`MIN_QC_PER_LOT = 8`), nếu chỉ còn `7` box đủ điều kiện thì lệnh `qc_sample.py draw` sẽ lấy cả `7` box đó và bù từ các lô khác cho đủ `60` box; nhóm phải kiểm hết `7` box, chọn quyết định **`Hold`**, ghi nguyên nhân gốc (`root_cause`) và giải thích thiếu mẫu vào trường **`qc_shortfall`** của lô đó trong **`ket-qua/diagnosis.json`** (ví dụ `"Còn 7 box trong bán kính 50 m sau sửa"`), và giữ nguyên `Hold` đến khi nộp (`submit-d25`).
