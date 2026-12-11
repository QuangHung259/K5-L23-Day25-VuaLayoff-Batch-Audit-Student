# TK-3 · lo6: đáy box Car và Cyclist lơ lửng ~0,5 m so với mặt đất

- **Mã:** TK-3
- **Batch:** lo6
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-Z
- **Hiện tượng:** Đáy box ở `lo6` cao hơn mặt đất cục bộ `ground_z` một cách hệ thống: `Car` có trung vị lệch `+0,518 m` với `74%` box vượt ngưỡng `0,35 m` (`n = 128`), `Cyclist` lệch `+0,555 m` với `68%` box vượt ngưỡng (`n = 59`), và `Pedestrian` lệch `+0,873 m` (`80%`, `n = 5`). Ở các lô sạch (`lo2`, `lo5`), trung vị `Car` chỉ là `0,079–0,143 m`.
- **Bằng chứng:**
  - `ket-qua/batch_report.json` (`lo6`, `batch_rule_base`, ngưỡng `0,35 m`): `median_gap_ground_car = 0,518 m` (`share_beyond = 0,74`), `median_gap_ground_cyclist = 0,555 m` (`share_beyond = 0,68`).
  - `ket-qua/flags.csv` ghi nhận `91` cờ `E2` ở `Car` và `40` cờ `E2` ở `Cyclist` trong `lo6`.
  - Sau khi hạ toàn lô `--dz -0.45`, `ket-qua/batch_report_sau_sua.json` cho thấy độ lệch trung vị giảm về mức sạch (`Car` còn `0,068 m`, `share_beyond` giảm từ `74% → 15%`; `Cyclist` còn `0,105 m`, `68% → 39%`), không còn cờ `L-Z`.
- **Ví dụ:** `lo6` frame `s01f43` các box `p3`, `p6`, `p9`, `p10`, `p11` (đều là `Car`, bị `rule_base` gắn cờ `E2` trong `flags.csv`).
- **Tác động:** Ảnh hưởng trực tiếp đến toàn bộ `187` box chính (`128 Car`, `59 Cyclist`) và `5 Pedestrian` trong bán kính 50 m của `lo6`. Nếu Release bản gốc, dữ liệu huấn luyện sẽ học sai cao độ mặt đường (~0,5 m), làm giảm mạnh IoU 3D và sai vị trí tiếp đất.
- **Đề nghị:** Kiểm tra lại tham số hiệu chuẩn trục Z (chiều cao cảm biến LiDAR hoặc phép biến đổi mặt đất ground-plane) khi xuất pre-label cho `lo6`; bổ sung bước kiểm tra tự động trung vị `(đáy box − ground_z)` trước khi giao lô.
- **Đã làm:** Nhóm đã chạy `fix_lot.py --dz -0.45` (và loại bỏ các ghost-box lẻ) xuất ra `ket-qua/lo6_fixed.json`. Sau sửa, `lo6` hết cờ `L-Z` trong `batch_report_sau_sua.json`; còn lại vài lỗi lẻ E2 ở `Pedestrian` (`n = 5`) do đứng trên vỉa hè.

