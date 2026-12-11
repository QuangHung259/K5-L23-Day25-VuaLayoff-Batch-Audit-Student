# TK-3 · Lô lo6 bị dịch cao độ trục Z (đáy box lơ lửng) trên Car và Cyclist

- **Mã:** TK-3
- **Batch:** lo6
- **Mức:** nang
- **Trạng thái:** mở
- **Kiểu:** L-Z
- **Hiện tượng:** Đáy box ở `lo6` cao hơn mặt đất cục bộ `ground_z` một cách hệ thống: `Car` có trung vị lệch `+0,518 m` với `74%` box vượt ngưỡng `0,35 m` (`n = 128`), `Cyclist` lệch `+0,555 m` với `68%` box vượt ngưỡng (`n = 59`), và `Pedestrian` lệch `+0,873 m` (`80%`, `n = 5`).
- **Bằng chứng:** `ket-qua/batch_report.json` (mục `lo6`, quy tắc `batch_rule_base`, ngưỡng `0,35 m`); `ket-qua/flags.csv` ghi nhận `91` cờ `E2` ở `Car` và `40` cờ `E2` ở `Cyclist` trong `lo6`; đối chiếu `ket-qua/batch_report_sau_sua.json` sau khi hạ toàn lô `--dz -0.45`, độ lệch trung vị giảm xuống mức tương đương các lô sạch (`Car` còn `0,068 m`, `Cyclist` còn `0,105 m`).
- **Ví dụ:** `lo6` frame `s01f43` các box `p3`, `p6`, `p9`, `p10`, `p11` (đều là `Car`, bị gắn cờ `E2` bởi `rule_base` trong `flags.csv`).
- **Tác động:** Ảnh hưởng trực tiếp đến gần như toàn bộ `187` box chính (`128 Car`, `59 Cyclist`) và `5 Pedestrian` trong phạm vi 50 m của `lo6`. Nếu Release mà không sửa, dữ liệu huấn luyện sẽ học sai cao độ mặt đường và vị trí tiếp đất của vật thể (~0,5 m), làm giảm mạnh IoU 3D.
- **Đề nghị:** Kiểm tra lại tham số hiệu chuẩn trục Z (chiều cao cảm biến LiDAR hoặc phép biến đổi tọa độ ground-plane) khi xuất pre-label cho `lo6`; bổ sung kiểm tra tự động trung vị `(đáy box − ground_z)` trước khi đẩy dữ liệu vào pipeline gán nhãn.
- **Đã làm:** Nhóm đã chạy `fix_lot.py` dịch toàn lô `lo6` với `--dz -0.45` và xuất ra `ket-qua/lo6_fixed.json`. Sau khi sửa, `Car` giảm độ lệch từ `0,518 m → 0,068 m` (`share_beyond` từ `74% → 15%`), `Cyclist` từ `0,555 m → 0,105 m` (`68% → 39%`), không còn cờ `L-Z` trong `batch_report_sau_sua.json`. Còn lại vài lỗi lẻ E2 ở Pedestrian (`n = 5`, trung vị `0,423 m`) do đứng trên vỉa hè.
