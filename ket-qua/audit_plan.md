# Kế hoạch kiểm định · Nhóm VuaLayoff

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- **H1 (L-Z · Lệch cao độ đáy box):** Có lô bị dịch trục Z hệ thống do sai hiệu chuẩn chiều cao cảm biến hoặc hậu xử lý mặt đất, làm đáy box lơ lửng hoặc cắm xuống đường ở các class chính (`Car`, `Cyclist`).
  - *Cách bác bỏ:* Bác bỏ lỗi cả lô nếu với mọi class có `n ≥ 12` (trong bán kính 50 m), `|trung vị(đáy box − ground_z)| ≤ 0,35 m` hoặc tỉ lệ box vượt 0,35 m cùng chiều `< 60%`.
- **H2 (L-SIZE · Co/phóng kích thước theo class):** Có lô bị nhân sai hệ số kích thước `(l, w, h)` trên một hoặc nhiều class (vd. `Car` bị co nhỏ đồng loạt) do cấu hình model/anchor.
  - *Cách bác bỏ:* Bác bỏ nếu với mọi class có `n ≥ 12`, ít nhất 2 trong 3 trung vị `(l, w, h)` nằm trong khoảng chuẩn Bảng 4.3 (và tỉ lệ box nằm trọn bảng không tụt xuống bất thường kiểu ≈ 0%).
- **H3 (L-XY · Dịch tâm ngang so với điểm LiDAR):** Có lô bị dịch tọa độ `(x, y)` hệ thống (do sai calib ngoại vi LiDAR–xe hoặc dịch khung), làm tâm điểm LiDAR lệch cùng chiều so với tâm box ở nhiều class.
  - *Cách bác bỏ:* Bác bỏ nếu sau khi khử sai lệch mặt nhìn về cảm biến (`sensor_side_bias`), độ lớn vector dịch chung `|(dx, dy)| ≤ 0,20 m` trên mọi class có `n ≥ 12`.
- **H4 (L-YAW · Đảo ngược góc hướng đầu–đuôi):** Có lô bị lật góc `yaw` 180° trên một class (đặc biệt `Cyclist` do LiDAR khó phân biệt đầu–đuôi).
  - *Cách bác bỏ:* Bác bỏ nếu tỉ lệ cặp `Cyclist`–`Car` gần nhất (`≤ 8 m`) chạy song song bị ngược chiều (`> 135°`) `< 60%` (hoặc số cặp song song `< 8`), **hoặc** khi mở `≥ 2` box và đối chiếu ảnh camera thấy hướng xe đúng (đang đi ngược chiều thật hoặc `Car` mới là vật quay ngược).

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
| --- | --- | --- | --- |
| Trung vị `(đáy box − ground_z)` và tỉ lệ lệch cùng chiều (`batch_rule_base`, L-Z) | Car, Cyclist, Pedestrian, Truck, Bus (`n ≥ 12`) | Mặt đất cục bộ quanh box (`ctx.ground_z`) | `\|trung vị\| > 0,35 m` **và** `≥ 60%` box vượt 0,35 m cùng chiều |
| Trung vị kích thước `(l, w, h)` và tỉ lệ trọn bảng (`batch_rule_size`, L-SIZE) | Car, Cyclist, Pedestrian, Truck, Bus (`n ≥ 12`) | Khoảng chuẩn Bảng 4.3 | `≥ 2` trong 3 trung vị `(l, w, h)` ra ngoài Bảng 4.3 |
| Vector dịch chung `(dx, dy)` sau khử `sensor_side_bias` (`batch_rule_xy`, L-XY) | Car, Cyclist, Pedestrian, Truck, Bus (`n ≥ 12`) | Tâm cụm điểm LiDAR trong vùng nới box | `\|dịch chung\| > 0,20 m` |
| Tỉ lệ cặp `Cyclist`–`Car` (`≤ 8 m`) song song ngược chiều (`batch_rule_yaw`, L-YAW) | Cyclist (so với Car gần nhất) | Góc lệch `yaw` (`< 45°` hoặc `> 135°`) | `≥ 60%` ngược chiều (`> 135°`) trên `≥ 8` cặp song song |
| Tỉ lệ mã lỗi từng box `E1–E7` (`batch_rule_ecode`) | Tất cả class | Quy tắc từng box | Chỉ ghi số tham khảo, không bật cờ lô |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
| --- | ---: | ---: | ---: | ---: | ---: |
| lo1 | 0 | 4 | 2 | 0 | 6 |
| lo2 | 0 | 4 | 2 | 0 | 6 |
| lo3 | 0 | 3 | 2 | 0 | 5 |
| lo4 | 0 | 4 | 2 | 0 | 6 |
| lo5 | 0 | 3 | 2 | 0 | 5 |
| lo6 | 0 | 4 | 2 | 0 | 6 |
| Dự phòng chung (P3 duyệt) | 0 | 0 | 0 | 6 | 6 |
| **Cộng** | **0** | **22** | **12** | **6** | **40** |

Cách rút box: Ưu tiên mở các box bị cờ nặng/đại diện nhất trong `flags.csv` (tối đa 3 box để xác nhận giả thuyết lỗi cả lô) + 1–2 box ngẫu nhiên ở các lô không có cờ để tránh bỏ sót. Vòng 3 mở ít nhất 2 box **khác** với Vòng 2 để xác minh sau khi sửa. QC ở T6 dùng seed `random.seed("VuaLayoff")` và không tính vào 40 lượt.

## 4. Khi nào dừng, khi nào kết luận

- **Khi script cảnh báo một lô:** Mở tối đa **3 box** (xem góc nhìn bên/BEV và ảnh camera) để xác nhận trước khi chạy `fix_lot.py` sửa cả lô. Mọi lần mở phải ghi 1 dòng `opened=Y` cùng mã vai `P1–P4` vào `ket-qua/audit_log.csv`.
- **Coi lô không có lỗi cả lô (`L-NONE`) khi:** Không có quy tắc nào vượt ngưỡng trên các class đủ mẫu (`n ≥ 12`), hoặc cảnh báo chỉ đến từ class mẫu nhỏ/lệch không cùng chiều; vẫn mở kiểm tra ngẫu nhiên 2–3 box để tránh bỏ sót lỗi mà script không bắt được (như sai class E4, thiếu box E5).
- **Kết luận là lỗi cả lô khi:** Chỉ số thống kê vượt ngưỡng đồng loạt trên mẫu đủ lớn (`n ≥ 12`, hoặc đủ cặp với L-YAW) **và** các box mở trực tiếp xác nhận cùng một chiều/kiểu lệch. Sau khi chạy `fix_lot.py`, phải đo lại bằng `batch_checks.py --fixed ket-qua` và mở lại ít nhất **2 box khác** ở Vòng 3 để xác minh; nếu phép sửa làm tệ hơn thì hoàn tác ngay.
- **Luật ra quyết định:** Nếu cảnh báo chỉ dựa trên mẫu nhỏ/bằng chứng mơ hồ → **Hold** (kèm `root_cause`); nếu vẫn còn lỗi cả lô không sửa triệt để được → **Rework** (kèm `root_cause`); nếu đã sửa sạch hoặc chỉ còn lỗi lẻ (ghi phiếu `TK-*`) → **Release**.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

- **15:40 (P1 + P2):** Đổi quy tắc `batch_rule_base` từ so với `REF_BASE` (ngưỡng 0,25 m, `n ≥ 5`) sang so với mặt đất cục bộ `ctx.ground_z`, nâng ngưỡng lên `0,35 m`, yêu cầu `≥ 60%` box lệch cùng chiều và `MIN_N = 12` để loại bỏ cảnh báo nhầm ở `lo1`, `lo3`, `lo4`, `lo5` (do đường cao hơn chuẩn hoặc `Pedestrian` đứng trên vỉa hè với `n < 12`).
