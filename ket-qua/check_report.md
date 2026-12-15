# Bảng đúng/sai của bộ kiểm tra · Day 27

| Luật | Sequence | Cờ báo | Đã xem | Đúng | Sai | Precision (đúng/đã xem) | Ghi chú |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| calib_step | sequence_01 | 1 | 1 | 1 | 0 | 1/1 | `cam03` frame 8–19 (`1.10 deg` ≈ 19 px) |
| moving_only | sequence_03 | 1 | 1 | 1 | 0 | 1/1 | `cam05` frame 0–9 (`moving-static 9.7 px`) |
| size_plausible | sequence_04 | 1 | 1 | 1 | 0 | 1/1 | `track 5` frame 0–19 (`l=9.50 m`) |
| size_drift | sequence_01 | 1 | 1 | 1 | 0 | 1/1 | `track 3` frame 10–19 (`+25%`, `4.35 -> 5.44 m`) |
| yaw_flip | sequence_03 | 1 | 1 | 1 | 0 | 1/1 | `track 2` frame 6–9 (lật `180.0 deg`) |
| implied_speed | sequence_03 | 2 | 2 | 2 | 0 | 2/2 | `track 4` & `track 6` frame 11–12 (`84 m/s`, ID swap) |
| no_support | sequence_04 | 1 | 1 | 1 | 0 | 1/1 | `track 90` frame 4–11 (`0` điểm LiDAR, box ma) |
| floating (Nhánh B) | 01..04 | 0 | 0 | 0 | 0 | — | `z_bottom` toàn bộ trong `[-1.90, -1.71] m` |
| point_drop (Nhánh B) | 01..04 | 0 | 0 | 0 | 0 | — | Không có track nào tụt điểm đột ngột (< 25% trung vị) |

*(Tổng cộng 8 cờ từ 6 luật mặc định trên `sequence_01..04`, đã xem và xác nhận đúng 8/8; cộng thêm 5 lượt mở ảnh đối chứng gồm 1 lượt mốc trước bước nhảy `sequence_01` f7 `cam03`, 1 lượt so sánh xe chạy `sequence_01` f10 `cam03`, 2 lượt kiểm mẫu sạch `sequence_02`, và 1 lượt so sánh xe đỗ `sequence_03` f4 `cam05` — tổng `13` lượt cho `sequence_01..04`; sau khi cộng thêm `4` lượt kiểm chứng hold-out `sequence_05`, tổng quỹ cả đợt là `17 / 30` lượt, tối đa `2` lượt/track và `5` lượt/sequence.)*

## Sequence sạch và kiểm tra độ chặt ngưỡng

- **`sequence_02` (0 cờ):** Toàn bộ 10 track có `size_cv = 0.0`, `max_yaw_jump_deg = 0.0°`, `speed_ms <= 13.06 m/s`, và độ lệch hình chiếu trung vị mọi camera đều dưới `3.06 px` (`<= 0.18°`), chênh lệch `xe chạy − xe đỗ` tối đa `1.46 px`. Hai lượt mở kiểm chứng trên `cam01` (xe đỗ track 2: `1.61 px`, trung vị `1.70 px`) và `cam05` (xe chạy track 7: `1.97 px`, trung vị `2.50 px`) xác nhận sequence sạch thật, **không phải do ngưỡng quá lỏng**; do đó nhóm **giữ nguyên bộ ngưỡng** (`calib_min_frames = 3`, `moving_px = 6.0`, `size_cv = 0.05`) mà không nới hay siết thêm.

## Bảng độ lệch trung vị xe đỗ / xe chạy theo camera (Nhánh B)

| Sequence | Camera | Trung vị xe đỗ (px) | Trung vị xe chạy (px) | Chênh lệch (chạy − đỗ) | Kết luận |
| --- | --- | ---: | ---: | ---: | --- |
| sequence_01 | cam01 | 2.41 | 2.01 | -0.40 | Sạch |
| sequence_01 | cam03 | 15.84 *(f0–7: 1.37; f8–19: 18.71)* | 13.28 *(f0–7: 2.89; f8–19: 20.53)* | +1.82 *(f8–19)* | **Lệch calibration** từ f8 (`calib_step`) |
| sequence_01 | cam05 | 2.44 | 2.15 | -0.29 | Sạch |
| sequence_02 | cam01 | 1.70 | 2.31 | +0.61 | Sạch |
| sequence_02 | cam03 | 1.60 | 3.06 | +1.46 | Sạch |
| sequence_02 | cam05 | 2.07 | 2.50 | +0.43 | Sạch |
| sequence_03 | cam01 | 2.19 | 1.71 | -0.48 | Sạch |
| sequence_03 | cam03 | 2.05 | 2.23 | +0.18 | Sạch |
| sequence_03 | cam05 | 2.08 *(f0–9: 1.93)* | 9.59 *(f0–9: 12.48; f10–19: 4.98)* | +10.55 *(f0–9)* | **Lệch đồng bộ** f0–9 (`moving_only`) |
| sequence_04 | cam01 | 2.58 | 2.09 | -0.49 | Sạch |
| sequence_04 | cam03 | 1.79 | 2.92 | +1.13 | Sạch |
| sequence_04 | cam05 | 3.08 | 2.31 | -0.77 | Sạch |

## Phân biệt đồng bộ và calibration

- **Calibration (`sequence_01`, `cam03`, frame 8–19):** Xe đỗ (nhóm track `2, 4, 5, 6` khả kiến trên `cam03`) lệch `18.71 px` (tăng vọt từ `1.37 px` ở f0–7) và xe chạy lệch `20.53 px` (tăng từ `2.89 px`). Cả hai nhóm lệch gần như nhau (~19 px ≈ `1.10°` với `fx = 1000 px`), đặc trưng của **lệch ngoại tham số camera (`SNS`)**.
- **Đồng bộ thời gian (`sequence_03`, `cam05`, frame 0–9):** Xe đỗ khớp ảnh với trung vị `1.93 px`, trong khi xe chạy lệch `12.48 px` (hiệu hai trung vị gộp f0–9 là `+10.55 px`; trung vị của hiệu `moving − static` tính từng frame trong `moving_only` là `9.7 px`). Độ lệch chỉ xuất hiện ở xe di chuyển nên là **lệch đồng bộ thời gian (`SNS` / `PRC`)**.

## Đối chiếu Hold-out `sequence_05` (chạy 1 lần sau tag `lock-d27`)

- **Precision hold-out:** `3/3` cờ đúng (`0` cờ sai; `4` lượt mở ảnh xác nhận trong `ket-qua/audit_log.csv` — tổng toàn đợt `17/30` lượt).

| Camera | Trung vị xe đỗ (px) | Trung vị xe chạy (px) | Cờ & Kiểm chứng | Kết luận |
| --- | ---: | ---: | --- | --- |
| `cam01` | `2.31` (f0–11) → `13.40` (f12–19) | `2.08` (f0–11) → `12.41` (f12–19) | `calib_step` f12–19 (`0.75°`, `1/1` đúng) | **Lệch calibration** từ f12 (`SNS`) |
| `cam03` | `2.29` | `2.62` | `implied_speed` `T3` (`95 m/s`) & `T8` (`91 m/s`) f14–15 (`2/2` đúng, tráo `(18.91; -6.07) ↔ (14.28; 1.79)`) | **Sạch cảm biến** · **ID swap `LBL`** tại f15 |
| `cam05` | `2.18` | `2.09` | `0` cờ | **Sạch** |
