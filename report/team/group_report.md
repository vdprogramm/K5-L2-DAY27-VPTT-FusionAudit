# Báo cáo nhóm · Day 27

## 1. Thông tin nhóm

- Tên nhóm: **VPTT** (`K5 · L2`)
- Nhánh thực hiện: **B** (6 luật mặc định + 2 luật mới `floating`, `point_drop` + bảng độ lệch trung vị xe đỗ / xe chạy theo từng camera)
- Danh sách thành viên, MSSV và phân công vai: xem [TEAM.md](../../TEAM.md)

## 2. Tóm tắt ngưỡng và kết quả kiểm định

- Bảng ngưỡng đã khóa tại tag `lock-d27`: xem `ket-qua/thresholds.yaml` (`calib_deg = 0.5`, `calib_min_frames = 3`, `moving_px = 6.0`, `moving_speed_ms = 1.5`, `size_cv = 0.05`, `yaw_jump_deg = 90`, `v_max_car_ms = 30`, `no_support_frames = 3`).
- Bảng đúng/sai bộ kiểm tra và tách calibration vs đồng bộ: xem `ket-qua/check_report.md` (8/8 cờ đúng, 0 cờ sai; `sequence_02` sạch thật với trung vị `1.60–3.06 px`).
- Quỹ lượt mở ảnh đã dùng: `13 / 30` lượt (chi tiết trong `ket-qua/audit_log.csv`, tối đa 3 lượt/track và 4 lượt/sequence).

## 3. Kết quả sequence kiểm tra (sequence 05)

Tóm tắt cờ phát hiện trong `ket-qua/flags_holdout.csv` sau tag `lock-d27`:

- Hiện chưa có dữ liệu `day27_holdout_seq05.zip` từ coach; toàn bộ `sequence_05` tạm xếp **Hold** (`sync_signature=chua_kiem`) và sẽ chạy `fusion_checks_l2.py` đúng 1 lần ngay sau khi nhận gói hold-out.

## 4. Quyết định bàn giao và điều kiện

Tổng hợp quyết định theo đơn vị nhỏ nhất (chi tiết trong `ket-qua/qc6.csv` và `ket-qua/decision.md`):

- **Release:** Toàn bộ `sequence_02` (`cam01`, `cam03`, `cam05`); `cam05` của `sequence_01`; phần cảm biến `cam01`/`cam03` của `sequence_03` và `sequence_04`.
- **Rework:**
  - `sequence_01`: `cam03` từ frame 8–19 (`calib_step = 1.10 deg`, `SNS`) và `track 3` frame 10–19 (`size_drift +25%`, `LBL`).
  - `sequence_03`: `cam05` frame 0–9 (`moving_only = 9.7 px`, `SNS`/`PRC`), `track 2` frame 6–9 (`yaw_flip 180°`, `LBL`), `track 4 & 6` frame 11–12 (`implied_speed 84 m/s` ID swap, `LBL`).
  - `sequence_04`: `track 5` frame 0–19 (`l = 9.50 m`, `LBL`) và `track 90` frame 4–11 (`0` điểm LiDAR, `MDL`/`LBL`).
- **Hold:** `sequence_05` chờ chạy kiểm tra hold-out một lần sau tag `lock-d27`.

## 5. Tổng hợp đóng góp và phần nâng cao (nếu có)

- Chi tiết đóng góp cá nhân và Exit ticket nằm trong từng tệp `report/team/<MSSV>_<HoTen>.md` (đủ 4 thành viên `P1..P4`).
- Phần nâng cao Nhánh B: đã bổ sung 2 luật `floating` và `point_drop` trong `scripts/fusion_checks_l2.py`, bảng độ lệch trung vị xe đỗ / xe chạy theo từng camera trong `ket-qua/check_report.md`, và kiểm thử sửa lỗi LBL `size_drift` (`sequence_01` `track 3` f10–19: `l: 5.44 -> 4.35 m`, `size_cv: 0.1111 -> 0.0`, `median_residual: 3.7 -> 2.2 px`, cờ `size_drift` biến mất).
- Điểm cộng Xưởng tính năng CVAT (+10): xem [ket-qua/cvat_features.md](../../ket-qua/cvat_features.md) và bộ công cụ chạy lại `ket-qua/tinh-nang/fusion_audit_pack.py` + `ket-qua/tinh-nang/audit_dashboard.html` (kèm nâng cấp extension `CVAT Lạc Hồng Dark & LiDAR Pro v1.5.0` chiếu cuboid 3D theo từng frame cho CVAT `v2.82.1`).
