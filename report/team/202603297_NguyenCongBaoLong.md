# Báo cáo cá nhân · Day 25

- **Họ và tên:** Nguyễn Công Bảo Long
- **Mã học viên / MSSV:** `2A202603297` (`202603297`)
- **Nhóm:** VuaLayoff (K5-L23)
- **Mã vai:** P1 · Trưởng nhóm (phụ trách kế hoạch, duyệt ngưỡng, nguyên nhân gốc, `TK-3.md`, `diagnosis.json`, chốt tag `lock-d25` / `submit-d25`)

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Làm quen thao tác sửa pre-label trên CVAT, nắm được các lỗi thường gặp (`E1`–`E7`) để xây dựng giả thuyết kiểm định cả lô. | Pre-label 3D dễ lệch nhẹ vị trí đáy box, kích thước hoặc quay ngược đầu–đuôi ở `Cyclist` tầm xa. | Chốt bảng ngưỡng script và phân bổ ngân sách 40 lượt soi trong `ket-qua/audit_plan.md`. |
| Lô của tôi ở vòng 1 (`lo1`, `lo2`) | `lo1` có lỗi cả lô `L-XY`; `lo2` không có lỗi cả lô (`L-NONE`). | Ở `lo1`, cả 3 class đều dịch cùng chiều trong `batch_report.json`: `Car` `(-0,261; +0,232) m` (`n=120`), `Cyclist` `(-0,160; +0,338) m` (`n=69`), `Pedestrian` `(-0,176; +0,282) m` (`n=9`). Ở `lo2`, mọi quy tắc trên class đủ mẫu (`n ≥ 12`) đều trong ngưỡng (`Car` shift `(-0,070; +0,031) m`, `gap_ground 0,079 m`). | Bàn giao `lo1`, `lo2` cho P2 mở box xác nhận ở Vòng 2 và chạy sửa `L-XY` cho `lo1`. |
| Lô của tôi ở vòng 2 (`lo6`) | `lo6` có lỗi cả lô `L-Z` (đáy box lơ lửng hệ thống) trên `Car` và `Cyclist`. | `batch_rule_base` báo `Car` lệch `+0,518 m` (`74%` vượt `0,35 m`, `n=128`), `Cyclist` lệch `+0,555 m` (`68%`, `n=59`); trong `flags.csv` có `91` cờ `E2` ở `Car` (vd. `s01f43: p3, p6, p9, p10, p11`). | Đề xuất sửa toàn lô `--dz -0.45` ra `lo6_fixed.json` và viết phiếu lỗi `ket-qua/tickets/TK-3.md`; bàn giao P2 xác minh Vòng 3. |
| Lô của tôi ở vòng 3 (`lo5`) | `lo5` không có lỗi cả lô (`L-NONE`), có thể `Release`. | `Car` (`n=123`) có `median_gap_ground 0,143 m`, `69%` trong Bảng 4.3, `shift_xy (-0,060; -0,036) m`; `Cyclist` (`n=49`) có `median_gap_ground 0,026 m`. Riêng `Pedestrian` (`n=10 < 12`) lệch Z không cùng chiều (`-0,45` đến `+1,06 m`). | Xác minh trực tiếp các box đại diện, không sửa hàng loạt để tránh làm hỏng lô sạch. |
| Một cảnh báo của script mà tôi cho là nhầm | Cảnh báo `L-Z` của code mẫu (dùng `REF_BASE`, ngưỡng `0,25 m`, `n ≥ 5`) trên `lo1`, `lo3`, `lo4` và `Pedestrian` ở `lo5`. | Ở `lo1` và `lo4`, mặt đường cục bộ cao hơn `REF_BASE` nên so với `ctx.ground_z` đáy `Cyclist` chỉ cao `0,21 m`; ở `lo5`, `Pedestrian` chỉ có `n=10` và lệch ngược chiều nhau do đứng trên vỉa hè. | Cùng P2 đổi sang đo so với `ctx.ground_z`, nâng ngưỡng lên `0,35 m`, thêm điều kiện `≥ 60%` cùng chiều và `MIN_N = 12` (ghi trong `script_note.md` và mục 5 của `audit_plan.md`). |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | *(Cập nhật 1 ví dụ cụ thể từ buổi mở box CVAT / QC trên `lo1` hoặc `lo6` trước khi nộp `submit-d25`)* | *(Ghi rõ `frame:box_id` và dấu hiệu thấy trên camera/LiDAR)* | Đưa vào slide 4 khi phản biện. |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu (cập nhật sau T7):**
- Lô `lo3` (`L-YAW`: `7/10 = 70%` cặp `Cyclist`–`Car` song song bị ngược chiều) có mẫu cặp nhỏ và LiDAR không phân biệt đầu–đuôi, nên nhóm giữ `Hold` ở `lock-d25` chờ xác nhận ảnh camera thay vì tự ý lật góc cả lô; sau khi đối chiếu đáp án ở T7 sẽ ghi nhận lại kết quả cuối.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   - *Lỗi một box* chỉ xảy ra rải rác, không đồng nhất chiều/độ lớn hoặc chỉ nằm trên vài đối tượng đơn lẻ (vd. `Pedestrian` ở `lo5` lệch cao độ từ `-0,45 m` đến `+1,06 m`). Ngược lại, *lỗi cả lô* là sai lệch có hệ thống cùng chiều/cùng quy luật lặp lại trên phần lớn box của một hoặc nhiều class đủ mẫu (`n ≥ 12`), thường bắt nguồn từ calib cảm biến, hậu xử lý hoặc cấu hình model.
   - Ví dụ xác minh được: **`L-Z` ở `lo6`** — trong `ket-qua/batch_report.json` (quy tắc `batch_rule_base`), trung vị `(đáy box − ground_z)` của `Car` là **`+0,518 m`** với **`74%`** box vượt `0,35 m` (`n = 128`), và `Cyclist` là **`+0,555 m`** với **`68%`** box vượt `0,35 m` (`n = 59`).

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   - Chỉ giữ phép sửa khi **cả hai** điều kiện đều đạt: (1) chạy lại `batch_checks.py --fixed ket-qua` cho thấy chỉ số lỗi giảm rõ rệt về mức lô sạch và không làm phát sinh cờ mới ở quy tắc khác; (2) mở trực tiếp **ít nhất 2 box khác** (chưa từng mở ở vòng phát hiện lỗi) trên CVAT ở Vòng 3 để xác minh hình học và ảnh camera đều khớp. Nếu chỉ số tệ hơn hoặc xuất hiện lỗi mới thì hoàn tác ngay.
   - Ví dụ ở **`lo4` (`L-SIZE`, `Car`)**: trước sửa trung vị `(l, w, h)` là `(3,540; 1,486; 1,274) m` với **`0%`** nằm trong Bảng 4.3 (`n = 135`); sau khi áp dụng `--class Car --scale-l/w/h 1.16 --keep-base` vào `lo4_fixed.json`, trung vị đạt `(4,106; 1,724; 1,478) m` với **`53%`** trong Bảng 4.3 và `median_gap_ground` giữ nguyên ở mức sạch (`0,092 m`). Xác minh thêm bằng cách mở `≥ 2` box `Car` khác trên `lo4` để kiểm tra box ôm sát cụm điểm LiDAR và đáy box vẫn chạm mặt đường.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   - Vì chuẩn QC yêu cầu tối thiểu `8` box mỗi lô (`MIN_QC_PER_LOT = 8`), nếu lô sau sửa chỉ còn `7` box đủ điều kiện thì nhóm phải giữ quyết định **`Hold`** (kiểm toàn bộ `7` box đó), điền `root_cause` hợp lệ và ghi giải thích thiếu mẫu vào trường **`qc_shortfall`** của lô đó trong **`ket-qua/diagnosis.json`** (và không được đổi sang `Release` trong `verdict_revised.json` sau mốc khóa).
