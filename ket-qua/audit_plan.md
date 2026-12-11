# Kế hoạch kiểm định · Nhóm VuaLayoff

Dữ liệu dùng khi lập kế hoạch: số box theo class và số frame của 6 lô (`python check_setup.py --data data --counts`).
lo1 220 box · lo2 145 · lo3 183 · lo4 170 · lo5 182 · lo6 192; mỗi lô 6 frame. Chỉ lo2 có Truck (11) và Bus (4).
Car và Cyclist có đủ box ở mọi lô; Pedestrian chỉ 5–14 box/lô, Truck/Bus chỉ có ở lo2.

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- H1 (`L-Z`): Có lô mà đáy box (z − h/2) của một class lệch đều khỏi mặt đất (do model hoặc lệch hiệu chỉnh cảm biến). Bác bỏ nếu với mọi lô, trung vị (đáy box − `ground_z`) của Car và Cyclist nằm trong ±0,2 m và lệch so với trung vị các lô còn lại ≤ 0,2 m.
- H2 (`L-SIZE`): Có lô mà kích thước Car bị co/giãn đồng loạt. Bác bỏ nếu mọi lô có ≥ 50% box Car nằm trong Bảng 4.3 và trung vị dài/rộng/cao của Car lệch ≤ 10% so với trung vị các lô còn lại.
- H3 (`L-XY`): Có lô mà tâm box lệch đều một hướng trên mặt bằng so với tâm cụm điểm LiDAR bên trong box. Bác bỏ nếu với mọi lô, trung vị vector (tâm điểm − tâm box) của Car có độ lớn ≤ 0,2 m.
- H4 (`L-YAW`): Có lô mà Cyclist bị quay ngược hướng hàng loạt. Bác bỏ nếu tỉ lệ Cyclist lệch yaw > 135° so với Car gần nhất trong 8 m ở mọi lô ≤ 1,5 lần trung vị các lô còn lại (hoặc chênh ≤ 15 điểm %).
- H5 (cảnh báo nhầm): Class có < 10 box trong lô (Pedestrian, Truck, Bus) không đủ để kết luận lỗi cả lô. Bác bỏ nếu khi mở box, cùng một lỗi lặp lại ở ≥ 3/3 box của class đó.

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box (z − h/2) | Car, Cyclist (Pedestrian/Truck/Bus chỉ khi n ≥ 10) | Đáy tham chiếu trong README | lệch > 0,25 m |
| Trung vị (đáy box − `ctx.ground_z`) | Car, Cyclist | 0 và trung vị các lô khác | \|lệch\| > 0,25 m và chênh lô khác > 0,2 m |
| Trung vị dài, rộng, cao | Car, Cyclist | Trung vị các lô khác | lệch > 10% ở ≥ 2 chiều |
| Tỉ lệ box nằm trong Bảng 4.3 | Car, Cyclist | Các lô khác | < 25% hoặc thấp hơn trung vị lô khác > 30 điểm % |
| Trung vị \|tâm điểm LiDAR − tâm box\| trên mặt bằng | Car (≥ 20 điểm trong box) | 0 và các lô khác | > 0,3 m và chênh lô khác > 0,2 m |
| Tỉ lệ Cyclist quay ngược (> 135° so với Car gần nhất trong 8 m) | Cyclist | Các lô khác | > 2 lần trung vị lô khác và ≥ 30% |
| Tỉ lệ box bị cảnh báo theo từng mã E (E2, E3, E6) | Mọi class | Các lô khác | > 2 lần trung vị lô khác |

Mọi quy tắc cả lô chỉ xét class có ≥ 10 box trong bán kính 50 m.

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | 4 | 2 | 1 | 7 |
| lo2 | 0 | 4 | 2 | 1 | 7 |
| lo3 | 0 | 3 | 2 | 1 | 6 |
| lo4 | 0 | 4 | 2 | 1 | 7 |
| lo5 | 0 | 3 | 2 | 1 | 6 |
| lo6 | 0 | 4 | 2 | 1 | 7 |
| **Cộng** | 0 | 22 | 12 | 6 | **40** |

Cách rút box: với lô có cảnh báo, mở 3 box có độ lệch lớn nhất theo chỉ số bị cảnh báo (ưu tiên box ≤ 30 m, ≥ 20 điểm LiDAR) + 1 box ngẫu nhiên cùng class (`random.seed("VuaLayoff")`). Lô không có cảnh báo: mở 3 box ngẫu nhiên (cùng seed) trải đều frame. Dự phòng 6 lượt chỉ dùng khi P3 duyệt.

## 4. Khi nào dừng, khi nào kết luận

- Script cảnh báo một batch: mở tối đa 3 box để xác nhận, xem góc nhìn bên (side view) và ít nhất 1 ảnh camera trước khi sửa cả batch. Riêng `L-YAW` cần xác nhận trên camera ít nhất 2 lần.
- Coi batch không có lỗi hàng loạt khi không quy tắc nào cảnh báo trên class có ≥ 10 box; vẫn mở ngẫu nhiên 3 box để tránh bỏ sót.
- Kết luận là lỗi hàng loạt khi script cảnh báo trên class có ≥ 10 box, độ lệch rõ hơn hẳn các lô khác, và ≥ 2/3 box mở ra thấy cùng một lỗi với cùng hướng/độ lớn. Sau khi sửa, `batch_report_sau_sua.json` hết cảnh báo và mở 2 box khác thấy đúng thì mới chốt.
- Chỉ 1/3 box xác nhận hoặc class < 10 box: không sửa cả lô, ghi phiếu lỗi lẻ, cân nhắc Hold.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

- thay đổi 16:00: bản kế hoạch push muộn (sau 15:00) vì nhóm cài môi trường và mở gói lô chậm.
- thay đổi 16:20: quy tắc cả lô chỉ xét class có ≥ 12 box (thay vì ≥ 10) vì lo5 Pedestrian (n = 10) cho cảnh báo L-Z nhầm: từng box lệch từ −0,45 đến +1,06 m, không cùng chiều.
- thay đổi 16:20: L-Z dùng \|trung vị (đáy box − `ground_z`)\| > 0,35 m và ≥ 60% box lệch cùng chiều (thay vì 0,25 m) vì sau khi sửa XY, Cyclist lo1 lên 0,31 m nhưng chỉ 46% box vượt; lô bình thường 0,03–0,21 m, lo6 0,52–0,56 m.
- thay đổi 16:20: L-SIZE bật khi ≥ 2 trong 3 trung vị l/w/h nằm ngoài Bảng 4.3 (thay vì so lệch 10% với lô khác) vì mỗi quy tắc chỉ thấy một lô; số của các lô khác vẫn ghi trong `evidence` để so.
- thay đổi 16:20: L-XY tách sai lệch do LiDAR chỉ thấy mặt hướng về cảm biến (Car ≈ 0,85 m) bằng bình phương tối thiểu, ngưỡng dịch chung > 0,20 m (thay vì trung vị \|tâm điểm − tâm box\| > 0,3 m) vì cách cũ báo mọi lô do sai lệch tự nhiên của Car.
- thay đổi 16:20: L-YAW chỉ xét cặp Cyclist–Car song song, bật khi ≥ 60% ngược và ≥ 8 cặp (thay vì > 2 lần trung vị lô khác và ≥ 30%); tỉ lệ mã E chỉ ghi số, không bật cờ vì E2/E6 nhiễu ở cả lô sạch (lo5 61 cờ E2).
- thay đổi 16:50: lo1 sửa `--dx -0.35 --dy 0.4` thay cho ước lượng đầu (−0,22; +0,27) vì sửa theo ước lượng đầu vẫn còn lệch (−0,07; +0,11) m.
