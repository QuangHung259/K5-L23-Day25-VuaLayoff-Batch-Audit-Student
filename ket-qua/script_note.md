# Ghi chú script · Nhóm VuaLayoff

Viết: P2 (script), P1 duyệt ngưỡng. Lệnh chạy:

```sh
python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv --range-table local/class_range_lot.csv
```

Mỗi quy tắc lô chỉ được bật cờ trên class có **≥ 12 box** trong bán kính 50 m (`MIN_N`). Lô không có cờ vẫn ghi đủ số đo của mọi quy tắc trong `evidence`, để bảo vệ được kết luận `L-NONE`.

## 1. Quy tắc đo cả lô bắt được gì, với ngưỡng nào

| Quy tắc | Mã | Đo gì | Ngưỡng | Lô bình thường | Lô bị cờ |
| --- | --- | --- | --- | --- | --- |
| `batch_rule_base` | L-Z | Trung vị (đáy box − mặt đất `ctx.ground_z`) theo class, và tỉ lệ box lệch cùng chiều | \|trung vị\| > 0,35 m **và** ≥ 60% box vượt 0,35 m | Car 0,05–0,14; Cyclist 0,03–0,21 m | **lo6**: Car 0,518 m (74% box), Cyclist 0,555 m (68%), n = 128 / 59 |
| `batch_rule_size` | L-SIZE | Trung vị l, w, h theo class so với Bảng 4.3; tỉ lệ box nằm trọn trong bảng | ≥ 2 trong 3 trung vị ra ngoài Bảng 4.3 | Car ≈ 4,03 × 1,73 × 1,50 m, 53–69% trong bảng | **lo4** Car 3,54 × 1,49 × 1,27 m (cả 3 chiều < cận dưới), 0% trong bảng, n = 135; Cyclist lo4 bình thường (1,90 × 0,68 × 1,77) |
| `batch_rule_xy` | L-XY | Bình phương tối thiểu: lệch(tâm điểm LiDAR − tâm box) = dịch chung + a·(hướng về cảm biến). Hạng `a` hút sai lệch do LiDAR chỉ thấy mặt hướng về xe (Car ≈ 0,85 m) | \|dịch chung\| > 0,20 m | ≤ 0,10 m mọi class | **lo1**: Car (−0,26; +0,23), Cyclist (−0,16; +0,34), Pedestrian (−0,18; +0,28) m, cả 3 class cùng chiều. Sửa `--dx -0.35 --dy 0.4` (xem mục 3) |
| `batch_rule_yaw` | L-YAW | Trong các cặp Cyclist–Car gần nhất (≤ 8 m) chạy song song (< 45° hoặc > 135°), tỉ lệ cặp ngược chiều (> 135°) | ≥ 60% và ≥ 8 cặp | 0/3 (lo2), 3/11 (lo4), 3/13 (lo5), 9/20 (lo1), 10/21 (lo6) | **lo3**: 7/10 = 70% |
| `batch_rule_ecode` | — | Tỉ lệ box theo từng mã E của các quy tắc từng box | Chỉ ghi số, không bật cờ | | |

Quy tắc từng box thêm hai mã để chọn box cần mở: `rule_reversed` (E1, Cyclist ngược Car gần nhất > 135°) và `rule_offset` (E7, chỉ cho Cyclist/Pedestrian, tâm điểm LiDAR lệch tâm box > 0,3 m).

Đã sửa vào `ket-qua/` (lo1, lo4, lo6) rồi chạy `--fixed ket-qua` ra `batch_report_sau_sua.json`. Chỉ còn lo3 bị cờ, vì lo3 chờ xác nhận bằng camera:

| Lô | Phép sửa thử | Trước → sau |
| --- | --- | --- |
| lo1 | `--dx -0.35 --dy 0.4` | dịch chung Cyclist (−0,16; +0,34) → (−0,02; +0,03); Car (−0,26; +0,23) → (0,00; −0,06); Pedestrian (−0,18; +0,28) → (0,00; +0,04) m |
| lo4 | `--class Car --scale-l/w/h 1.16 --keep-base` (1/0,86) | Car 3,54 × 1,49 × 1,27 → 4,11 × 1,72 × 1,48; 0% → 53% trong bảng |
| lo6 | `--dz -0.45` | Car 0,518 → 0,068; Cyclist 0,555 → 0,105 m |
| lo3 | chưa sửa. Thử trong `local/fix_try/`: `--class Cyclist --dyaw 3.14159` (**chỉ làm nếu ảnh camera xác nhận**) | 70% → 30% ngược |

Đáy box của lô `lo4` giữ nguyên (`--keep-base`), vì khoảng cách từ đáy box Car tới mặt đất ở lô này (0,091 m) đã bằng các lô khác. Nếu model co box quanh tâm thì đáy box phải cao thêm khoảng 0,11 m.

## 2. Cảnh báo nhầm đã thấy (lô nào, vì sao)

- **Code mẫu `batch_rule_base` (so với REF_BASE, ngưỡng 0,25 m, n ≥ 5)** cảnh báo L-Z ở lo1, lo3, lo4, lo6. Ba lô lo1, lo3, lo4 là báo nhầm:
  - lo1 và lo4: Cyclist có trung vị đáy box là −1,18 và −1,14 m, cao hơn REF_BASE khoảng 0,4 m. Nhưng so với mặt đất ngay quanh box thì đáy box chỉ cao 0,21 m, cùng mức với các lô khác. Đường ở cảnh này cao hơn, model không sai. Vì vậy nhóm đổi sang so với `ctx.ground_z`.
  - lo3: Pedestrian chỉ có 7 box (−1,73 so với −1,46).
- **lo5 Pedestrian (n = 10)**: trung vị khoảng cách tới mặt đất là 0,49 m, nhưng từng box dao động từ −0,45 đến +1,06 m (ví dụ `s02f33:p18` +1,06, `s01f18:p12` −0,45). Lệch không cùng chiều nên đây là lỗi lẻ, không phải lỗi cả lô. Pedestrian hay đứng trên vỉa hè, còn vòng 0–4 m quanh box lại lấy mặt đường thấp hơn nên ước lượng mặt đất bị lệch. Để tránh báo nhầm, nhóm thêm điều kiện n ≥ 12 và ≥ 60% box lệch cùng chiều.
- **lo1 sau khi sửa XY**: khoảng cách đáy box Cyclist tới mặt đất tăng từ 0,21 lên 0,31 m, vượt ngưỡng cũ 0,30 m nên bị báo nhầm L-Z. Chỉ 46% box vượt ngưỡng, nên nhóm nâng ngưỡng lên 0,35 m.
- **E2 từng box nhiễu nhiều**: lo5 61 cờ, lo1 90, lo2 15 dù các lô này không có L-Z. Không dùng số cờ E2 để kết luận cho cả lô.
- **E6 (< 5 điểm)** có ở mọi lô, kể cả lô sạch (lo5 có 10 cờ, lo1 có 18): Car ở 30–50 m có 0–9% box dưới 5 điểm ở cả 6 lô. Phần lớn là vật ở xa hoặc bị che, chưa chắc là box ma. Chỉ ghi vào phiếu lỗi sau khi mở box xem.
- **lo2 Truck** có dịch XY (−0,32; +0,07) m nhưng chỉ có 8 box, Bus chỉ có 2 box. Script không bật cờ vì dưới `MIN_N`.

## 3. Thứ script không bắt được và cách nhóm bù bằng mở box

- **Chiều đầu–đuôi (L-YAW)**: LiDAR không phân biệt được đầu và đuôi xe. Script chỉ so Cyclist với Car gần nhất, và cũng có người đi xe đạp ngược chiều thật. Cờ lo3 chỉ dựa trên 10 cặp, nên **phải mở ≥ 2 box và xem ảnh camera** trước khi kết luận: `lo3 s01f33:p6`, `s03f14:p17`, `s03f45:p3` (đều có cờ E1). Nếu Car bị lật thay vì Cyclist thì script vẫn chỉ thấy cặp ngược, nên khi xem camera phải xem cả Car.
- **Một lỗi chỉ ở một class ít box** (Pedestrian, Truck, Bus, n < 12): script cố ý không bật cờ. Nếu ngân sách còn, mở 1–2 box Pedestrian ở lo5 để chắc đó là lỗi lẻ.
- **Box ma và thiếu box (E5, E6)**: script không đếm được vật bị bỏ sót. Phần này ghi vào phiếu lỗi khi mở box và QC.
- **Sai class (E4)**: script không kiểm. Phần này để QC kiểm.
- **Ước lượng L-XY bị hụt**: khung box chỉ nới 0,5 m mỗi bên để gom điểm, nên box càng lệch xa thì càng gom thiếu điểm của vật, và độ lệch đo được nhỏ hơn thật. Lần đầu đo ra (−0,22; +0,27). Sửa theo số đó xong thì Cyclist vẫn còn lệch (−0,07; +0,11). Thử thêm (−0,25; 0,35), (−0,3; 0,4), (−0,35; 0,4), (−0,35; 0,45) thì (−0,35; +0,4) cho độ lệch còn lại ≤ 0,06 m ở cả 3 class, ngang các lô sạch. Gặp lô L-XY thì phải sửa, đo lại, rồi lặp đến khi hết lệch, không dùng ngay số đo lần đầu.
- **Độ lớn phép sửa** là ước lượng từ trung vị, sai số khoảng ±0,05 m với dz và ±0,03 với hệ số kích thước. Sau khi sửa, cần mở lại ≥ 2 box khác để xác minh (vòng 3).

Số liệu chi tiết theo class × khoảng cách × lô nằm ở `local/class_range_lot.csv`, dùng cho `model_defect_report.md`.
