# Báo cáo cá nhân — VoTienPhat-2A202603130

## 1. Thông tin thành viên

- Họ tên: Võ Tiến Phát
- MSSV: `2A202603130`
- Email: `26ai.phatvt@vinuni.edu.vn`
- Bí danh & vai trò trong nhóm: `P1` — Trưởng guideline (chốt ngưỡng `ket-qua/thresholds.yaml`, ghi lý do từ phân bố; phụ trách `sequence_01`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: Chốt toàn bộ bộ ngưỡng `ket-qua/thresholds.yaml` (giữ `calib_deg: 0.5` theo tiêu chí lô), nổi bật là `size_cv: 0.05` (40/41 track `<= 0.021`, tách outlier `0.1111` ở `sequence_01` track 3) và `moving_speed_ms: 1.5` (25/41 track xe đỗ `<= 0.75 m/s`, 16/41 track xe chạy `>= 6.77 m/s`, khoảng trống rộng `0.75–6.77 m/s`).
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): `sequence_01` / frame `10` / track `2` (xe đỗ nhìn thấy trên `cam03`, đối chiếu mốc f7 `0.79 px`) và track `7` (xe chạy `20.53 px`) / `cam03` (`calib_step`) — **đúng**: xe đỗ track `2` nhảy lên `17.74 px` (trung vị xe đỗ `2,4,5,6` f8–19 là `18.71 px`, tăng từ `1.37 px` ở f0–7), tương đương mức lệch xe chạy (`20.53 px`), xác nhận lệch ngoại tham số `1.10 deg` (`SNS`).
- Kiểm thử sửa lỗi LBL Nhánh B trên `sequence_01`: Đã sửa thử `size_drift` của `track 3` đoạn `frame 10–19` (`l: 5.440 m -> 4.352 m`) trên bản sao cục bộ rồi chạy lại `fusion_checks_l2.py` — kết quả `size_cv` giảm từ `0.1111` về `0.0`, `median_residual_px` giảm từ `3.7 px` xuống `2.2 px`, cờ `size_drift` biến mất hoàn toàn (`2 -> 1` cờ, chỉ còn `calib_step` trên `cam03`).
- Một lần đổi ý khi thấy số liệu mới: Ban đầu định giữ `v_max_car_ms = 50` theo mặc định và suýt ghi nhầm `track 1` vào `audit_log.csv` trên `cam03` từ bảng tổng hợp; sau khi kiểm tra phân bố `track_health_01..04.csv` (tốc độ tối đa thực chỉ `13.36 m/s`) và chiếu trực tiếp trên `cam03` (phát hiện `track 1` nằm ngoài góc nhìn `cam03`, chỉ thấy xe đỗ `2, 4, 5, 6`), đã hạ `v_max_car_ms = 30 m/s` và đổi đối tượng kiểm chứng `cam03` sang `track 2`.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: So sánh độ lệch giữa **xe đỗ** và **xe chạy** trên cùng camera — calibration làm cả hai nhóm lệch như nhau (`18.71` vs `20.53 px` trên `seq01 cam03` f8–19), còn đồng bộ giữ xe đỗ khớp (`1.93 px`) và chỉ kéo lệch xe chạy (`12.48 px` trên `seq03 cam05` f0–9).
- Đóng góp Xưởng tính năng CVAT (+10 điểm cộng): Nâng cấp extension `CVAT Lạc Hồng Dark & LiDAR Pro` lên `v1.5.0` (chiếu cuboid 3D theo `calib_log.json` từng frame ngay trên CVAT `v2.82.1`, vẽ vector độ lệch px, đếm điểm LiDAR chống box ma, nhảy cờ `Alt+[/]`, copy dòng `audit_log.csv`) và viết bộ công cụ `ket-qua/tinh-nang/fusion_audit_pack.py` + hồ sơ `ket-qua/cvat_features.md`.

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`: `ket-qua/thresholds.yaml` (6 ngưỡng + lý do từ phân bố), `ket-qua/flags_01.csv` (2/2 cờ đúng), `ket-qua/audit_log.csv` (4 lượt của `P1` trên `sequence_01`: f7/f10 track `2` `cam03`, f10 track `7` `cam03`, f10 track `3` `cam01`), `ket-qua/cvat_features.md`, `ket-qua/tinh-nang/fusion_audit_pack.py`, và task CVAT local `D27-VPTT-seq01`.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi lệch đồng bộ thời gian (time-sync) giữa camera và LiDAR/nhãn, mã nguyên nhân `SNS` (hoặc `PRC`).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để giữ tính khách quan của tập kiểm tra (hold-out), tránh việc nhìn kết quả sequence 05 rồi chỉnh ngưỡng cho vừa khít (overfit).
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân có thể là (1) tráo ID giữa hai xe (ID swap) hoặc (2) nhảy vị trí box do gán nhãn sai/nhầm frame. Mở 1 lượt ảnh tại frame chuyển tiếp (nơi tốc độ tăng vọt) để xem box mang track ID đó có nhảy sang một chiếc xe khác hay không.
