# Báo cáo lỗi model · Nhóm VuaLayoff

## 1. Tóm tắt

Trong 6 lô, script và các lượt mở box tìm thấy 3 lô có lỗi cả lô rõ ràng: **lo1 L-XY** (mọi box lệch khoảng (−0,35; +0,4) m trên mặt bằng), **lo4 L-SIZE** (Car nhỏ đi còn 0,86 lần ở cả 3 chiều), **lo6 L-Z** (mọi box cao hơn mặt đất khoảng 0,45 m). Cả 3 lô đã được sửa bằng một phép biến đổi chung (`fix_log.csv`), và `batch_report_sau_sua.json` không còn cờ ở 3 lô này. **lo3** có dấu hiệu L-YAW (7/10 cặp Cyclist–Car song song bị ngược chiều), nhưng mẫu nhỏ và chưa được camera xác nhận, nên nhóm để Hold và chưa sửa. **lo2** và **lo5** không có lỗi cả lô. Ngoài ra, ở mọi lô model đều có hai lỗi chung: vẽ box Car lên chính xe thu dữ liệu, và vẽ Car ngắn hơn kích thước điển hình của VF.

## 2. Lỗi theo class × khoảng cách × batch

**2a. Tỉ lệ box bị cờ** (số box có ≥ 1 mã E1/E2/E3/E6/E7 trên tổng box của class trong khoảng đó, đo trên pre-label gốc, khoảng cách tính trên mặt bằng từ cảm biến):

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Nguồn số |
|---|---|---:|---:|---:|---|
| lo1 | Car | 10/29 (34%) | 22/55 (40%) | 24/57 (42%) | flags.csv |
| lo1 | Cyclist | 9/9 (100%) | 35/35 (100%) | 19/25 (76%) | flags.csv |
| lo1 | Pedestrian | 1/1 (100%) | 3/3 (100%) | 4/5 (80%) | flags.csv |
| lo2 | Car | 1/17 (6%) | 3/17 (18%) | 4/27 (15%) | flags.csv |
| lo2 | Truck | 0/3 (0%) | 1/3 (33%) | 0/2 (0%) | flags.csv |
| lo2 | Bus | – | – | 1/2 (50%) | flags.csv |
| lo2 | Cyclist | 1/3 (33%) | 8/16 (50%) | 6/11 (55%) | flags.csv |
| lo2 | Pedestrian | 2/3 (67%) | 0/5 (0%) | 3/5 (60%) | flags.csv |
| lo3 | Car | 4/31 (13%) | 6/43 (14%) | 23/64 (36%) | flags.csv |
| lo3 | Cyclist | 4/9 (44%) | 11/15 (73%) | 8/14 (57%) | flags.csv |
| lo3 | Pedestrian | – | 1/3 (33%) | 2/4 (50%) | flags.csv |
| lo4 | Car | 17/28 (61%) | 24/51 (47%) | 24/56 (43%) | flags.csv |
| lo4 | Cyclist | 3/4 (75%) | 12/16 (75%) | 2/10 (20%) | flags.csv |
| lo4 | Pedestrian | – | 1/2 (50%) | 2/3 (67%) | flags.csv |
| lo5 | Car | 8/29 (28%) | 17/36 (47%) | 16/58 (28%) | flags.csv |
| lo5 | Cyclist | 4/4 (100%) | 14/24 (58%) | 9/21 (43%) | flags.csv |
| lo5 | Pedestrian | 2/2 (100%) | 4/6 (67%) | 2/2 (100%) | flags.csv |
| lo6 | Car | 29/32 (91%) | 32/51 (63%) | 32/45 (71%) | flags.csv |
| lo6 | Cyclist | 9/9 (100%) | 29/31 (94%) | 7/19 (37%) | flags.csv |
| lo6 | Pedestrian | – | 2/3 (67%) | 2/2 (100%) | flags.csv |

**2b. Chỉ số của lỗi cả lô theo khoảng cách** (`src/batch_checks.py --range-table`, pre-label gốc):

| Batch | Class | Chỉ số | < 15 m | 15–30 m | 30–50 m | Lô sạch để so |
|---|---|---|---:|---:|---:|---|
| lo6 | Car | trung vị khoảng cách đáy box − mặt đất (m) | 0,59 | 0,43 | 0,50 | lo3 0,06 / 0,08 / −0,02; lo5 0,15 / 0,15 / 0,11 |
| lo6 | Cyclist | trung vị khoảng cách đáy box − mặt đất (m) | 0,85 | 0,80 | 0,23 | lo3 0,06 / 0,11 / −0,02 |
| lo4 | Car | trung vị dài × rộng × cao (m) | 3,54 × 1,47 × 1,24 | 3,53 × 1,48 × 1,27 | 3,54 × 1,49 × 1,30 | lo3 4,20 × 1,74 × 1,47 / 4,03 × 1,72 × 1,49 / 3,99 × 1,74 × 1,52 |
| mọi lô | Car | trung vị score của model | 0,68–0,93 | 0,35–0,65 | 0,43–0,54 | |

Đọc bảng:
- Lỗi ở lo4 và lo6 **không phụ thuộc khoảng cách**: Car lo4 ngắn khoảng 3,54 m ở cả 3 khoảng, và đáy box Car lo6 cao 0,43–0,59 m ở cả 3 khoảng. Một lỗi do model nhìn kém thì phải nặng hơn ở xa, nên đây là một phép biến đổi áp cho cả lô.
- Cyclist lo6 ở 30–50 m chỉ lệch 0,23 m, vì ở xa mặt đất có ít điểm và cách ước lượng mặt đất kém hơn. Lệch thật của lô vẫn khoảng 0,45 m.
- Score của model giảm mạnh theo khoảng cách ở mọi lô. Đây là điểm yếu chung của model, không phải lỗi của lô.

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (nhãn / model / cảm biến / quy trình) | Bằng chứng |
|---|---|---|
| lo1 | cảm biến | Cả 3 class dịch cùng một vector (Car (−0,26; +0,23), Cyclist (−0,16; +0,34), Pedestrian (−0,18; +0,28) m) dù hướng xe rất khác nhau, nên lỗi nằm ở phép biến đổi tọa độ LiDAR–xe, không ở cách model vẽ từng box. Car gần chỉ chứa 63% điểm, sau khi sửa lên 94% (TK-1). |
| lo3 | model (chưa xác nhận) | 7/10 cặp Cyclist–Car song song bị ngược chiều, trong khi lô khác 0–48%. LiDAR không phân biệt được đầu và đuôi Cyclist, và chưa có lượt xem camera xác nhận, nên để Hold. |
| lo4 | model | Chỉ class Car bị co, cả 3 chiều cùng một hệ số khoảng 0,86, đáy box vẫn sát đất; Cyclist cùng lô bình thường. Lỗi theo class nên nằm ở bước hậu xử lý kích thước của model (TK-2). |
| lo6 | cảm biến | Mọi class cùng cao thêm khoảng 0,45–0,5 m, không phụ thuộc khoảng cách, nên nghi sai chiều cao lắp cảm biến hoặc mặt phẳng đất khi xuất pre-label (TK-3). |
| mọi lô | model / quy trình | Model vẽ box Car (lo2 là Truck) lên chính xe thu dữ liệu, tâm box cách cảm biến < 1,5 m: lo1 5 box, lo2 1, lo3 6, lo4 5, lo5 5, lo6 7. Quy trình không lọc vùng quanh xe trước khi suy luận. Nhóm đã xóa ở lo5 và lo6; ở lo1–lo4 chưa xóa, vì xóa thì mẫu QC đã rút không còn khớp. |
| mọi lô (trừ lo2) | model | Car ngắn hơn: trung vị 3,99–4,12 m ở lo1, lo3, lo5, lo6, trong khi lo2 là 4,39 m và Car điển hình của VF là 4,42 m. Lệch đều ở mọi lô cùng model, nên theo luật quyết định đây là lỗi của model: ghi ở đây, lô vẫn Release. |

## 4. So với Day 24

Đối chiếu trực tiếp từ báo cáo Day 24 của chính 4 thành viên nhóm (`NhomMoiNgayMotTen`, bộ v1 `301` cuboid trên `L1`–`L4` và mẫu QC 5 `60` hộp):

1. **Lỗi hình học (`E2` sai đáy, `E3` Car ngắn, `E1` ngược hướng Cyclist):** Ở Day 24 vòng 1, nhóm mắc `14` ca `E2` (đáy lệch `ground_z` từ `0,21–0,91 m`) và `5` ca `E3`; dù vòng 2 cổng `checks.py` (`R_DAY ≤ 0,20 m`) đưa `E2` về `0/60` trên QC 5, mẫu QC 5 vẫn sót **`6/60` hộp sai kích thước E3** (Car `3,45–3,73 m` dưới ngưỡng `3,80 m` ở `L2`/`L3`/`L4`, Pedestrian `0,94–1,00 m`) và **`2/60` ca `E1` nặng ở Cyclist** (`s01f59 #5729`, `s05f24 #5727`, đồng thuận qua cả 6 snapshot mà không sửa). Điểm khác biệt với Day 25 là ở Day 24 các lỗi này rải rác từng hộp do người gán/chưa soi đủ camera, còn ở Day 25 chúng xuất hiện thành **lỗi cả lô** từ model hoặc cảm biến (`lo6` 187 box Car+Cyclist lơ lửng `+0,52–0,56 m`, `lo4` 135/135 Car co cùng hệ số `~0,86`, `lo3` 7/10 cặp Cyclist–Car ngược hướng `L-YAW`, và Car ở cả `lo1/lo3/lo5/lo6` đều ngắn còn `3,99–4,12 m`).
2. **Sót vật (`E5`), giữ hộp ma trên vật cứng (`E6`) và sai `occluded` (`E8`) khi dùng pre-label:** Ở Day 24, pre-label PointPillars có `487` hộp, nhóm xóa `209` (`43%`) nhưng chỉ thêm `23`; QC 5 vẫn sót **`7` ca thiếu vật E5** trên `3/8` frame quét (gồm `3` ca nặng ≤ 30 m: Pedestrian `13,0 m`, 2 Cyclist `14,0–14,9 m`), **`3/60` hộp ma E6** trên bụi cây/bãi xe đạp (`#5578`, `#5613`, `#5703`), và **`7/60` ca `E8` (`occluded=0`)** (`10/19` dòng audit vòng 2). Điểm yếu chung lặp lại sang Day 25 là các script chỉ đo hình học LiDAR đều bỏ sót hộp ma có nhiều điểm (ở Day 25 là `5–7` box Car vẽ lên chính xe thu dữ liệu `< 1,5 m` ở mọi lô) và không tự phân biệt được đầu–đuôi ở `lo3` nếu thiếu bước đối chiếu ảnh camera.

## 5. Chưa xem

- **lo3, Cyclist, hướng đầu–đuôi:** chưa có lượt xem camera xác nhận 3 box `s01f33:p6`, `s03f14:p17`, `s03f45:p3`, nên lô vẫn Hold.
- **Pedestrian ở mọi lô, Truck và Bus ở lo2:** mỗi lô chỉ có 2–13 box, dưới ngưỡng 12 box nên script không kết luận cho cả lô. Pedestrian lo5 có trung vị khoảng cách tới mặt đất 0,49 m nhưng lệch không cùng chiều (từ −0,45 đến +1,06 m); chưa mở box để xem có phải người đứng trên vỉa hè không.
- **Sai class (E4) và thiếu box (E5):** script không đo, chỉ QC mới thấy được.
- **Box ở 30–50 m có ít điểm:** 0–9% Car ở khoảng này có < 5 điểm; chưa mở để phân biệt box ma với vật ở xa.
