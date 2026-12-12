# Quyết định cho 6 batch · Nhóm VuaLayoff

Seed QC: `random.seed("VuaLayoff")` · lệnh: `python scripts/qc_sample.py draw data --group VuaLayoff --fixed ket-qua --out ket-qua/qc.csv` · số box: 60 (lo1 10, lo2 9, lo3 11, lo4 10, lo5 11, lo6 9)

Tổng hợp: `python scripts/qc_sample.py summary ket-qua/qc.csv --data data --fixed ket-qua` → 60/60 box hợp lệ, rút trên tệp cuối (`lo1/lo4/lo5/lo6_fixed.json`, pre-label gốc cho lo2, lo3). Người chấm: P1 lo1–lo2, P2 lo3–lo4, P3 lo5, P4 lo6.

| Batch | Quyết định | Lỗi hàng loạt | Số lỗi `chinh` trong mẫu | Số lỗi `nang` | Nguyên nhân gốc | Số liệu |
|---|---|---|---|---:|---|---|
| lo1 | Release | L-XY (Car, Cyclist, Pedestrian), đã sửa `--dx -0.35 --dy 0.4` | 3/10 (E2 ×3) | 0 | cảm biến | Dịch chung trước sửa Car (−0,26; +0,23), Cyclist (−0,16; +0,34) m → sau sửa ≤ 0,06 m. QC: 3 E2 lẻ (+0,83, +0,36, −0,39 m), không lặp > 30% |
| lo2 | Release | L-NONE | 2/9 (E7, E2) | 0 | — | Không quy tắc nào vượt ngưỡng; Car đáy − mặt đất 0,08 m, shift (−0,07; +0,03) m. Truck lệch (−0,32; +0,07) nhưng n = 7 < 12. QC 7/9 OK |
| lo3 | Hold | L-YAW (Cyclist), chưa sửa | 2/11 (E7, E2) | 0 | model | Script: 7/10 cặp Cyclist–Car ngược chiều (70% ≥ 60%), nhưng chỉ 10 cặp và chưa xác nhận trên camera. QC 9/11 OK, không thấy E1 trong mẫu; luật gợi ý Release, nhóm giữ Hold vì bằng chứng mơ hồ |
| lo4 | Release | L-SIZE (Car), đã sửa `--class Car --scale 1.16 --keep-base` | 1/10 (E2) | 2 (E1 ×2) | model | Car trước sửa 3,54 × 1,49 × 1,27 m, 0% trong Bảng 4.3 → 4,11 × 1,72 × 1,48 m, 53%. QC: 2 E1 cùng frame s02f06 là lỗi lẻ (20% < 30%), ghi phiếu lỗi |
| lo5 | Release | L-NONE, xóa 5 box ma quanh xe ego | 5/11 (E2 ×3, E6, E7) | 0 | — | Car đáy − mặt đất 0,14 m, Cyclist 0,03 m như các lô khác. Pedestrian n = 10 lệch không cùng chiều (−0,45 đến +1,06 m) là lỗi lẻ. QC: mã lặp nhiều nhất E2 3/11 = 27% < 30% |
| lo6 | Release | L-Z (Car, Cyclist), đã sửa `--dz -0.45` + xóa 7 box ma quanh xe ego | 2/9 (E2 ×2) | 0 | cảm biến | Đáy − mặt đất trước sửa Car +0,52 m, Cyclist +0,55 m (các lô khác 0,03–0,14) → sau sửa +0,07 / +0,10 m. QC: 2 E2 lẻ cắm xuống (−0,59, −0,73 m), 7/9 OK |

Luật quyết định nhóm dùng: giữ luật trong README, xét trên tệp cuối. Gợi ý của `qc_sample.py summary` là Release cho cả 6 lô (không mã nào lặp > 30% mẫu). Nhóm chỉ đổi một chỗ: lo3 giữ **Hold** thay vì Release, vì cảnh báo L-YAW của script dựa trên 10 cặp và LiDAR không phân biệt đầu–đuôi; chưa xem camera thì chưa đủ để Release hay Rework. Lỗi lẻ (E2, E7, E1 rải rác; box ma ở vị trí xe ego có ở cả 6 lô) là lỗi chung của model, ghi vào `model_defect_report.md` và phiếu lỗi, không làm lô hỏng.

Ghi chú QC lo6 (P4): 9 box được kiểm bằng số đo LiDAR trên `lo6_fixed.json` (đáy box so với mặt đất, kích thước so với Bảng 4.3, số điểm trong box, lệch tâm), cùng cách P1 và P3 đã dùng.
