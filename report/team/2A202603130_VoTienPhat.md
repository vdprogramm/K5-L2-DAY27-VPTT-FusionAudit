# Báo cáo cá nhân — VoTienPhat-2A202603130

## 1. Thông tin thành viên

- Họ tên: Võ Tiến Phát
- MSSV: `2A202603130`
- Email: `26ai.phatvt@vinuni.edu.vn`
- Bí danh & vai trò trong nhóm: `P1` — Trưởng guideline (chốt ngưỡng `ket-qua/thresholds.yaml`, ghi lý do từ phân bố; phụ trách `sequence_01`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: Chốt `size_cv: 0.05` (40/41 track `<= 0.021`, tách outlier `0.1111` ở `sequence_01` track 3) và `moving_speed_ms: 1.5` (25/41 track xe đỗ `<= 0.75 m/s`, 16/41 track xe chạy `>= 6.77 m/s`).
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): `sequence_01` / frame `10` / track `1` / `cam03` (`calib_step`) — **đúng**: xe đỗ lệch `18.71 px` (tăng từ `1.37 px` ở f0–7), tương đương mức lệch của xe chạy (`20.53 px`), xác nhận lệch ngoại tham số `1.10 deg` (`SNS`).
- Một lần đổi ý khi thấy số liệu mới: Ban đầu định đặt `v_max_car_ms = 50` theo mặc định, nhưng sau khi xem `track_health_01..04.csv` thấy tốc độ tối đa thực tế chỉ là `13.36 m/s` nên hạ xuống `30 m/s` để nhạy hơn với ID swap mà vẫn an toàn.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: So sánh độ lệch giữa **xe đỗ** và **xe chạy** trên cùng camera — calibration làm cả hai nhóm lệch như nhau (`18.71` vs `20.53 px`), còn đồng bộ giữ xe đỗ khớp (`1.93 px`) và chỉ kéo lệch xe chạy (`12.48 px`).

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`: `ket-qua/thresholds.yaml` (6 ngưỡng + lý do), `ket-qua/flags_01.csv` (2/2 cờ đúng), `ket-qua/audit_log.csv` (4 lượt của `P1` trên `sequence_01`).

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi lệch đồng bộ thời gian (time-sync) giữa camera và LiDAR/nhãn, mã nguyên nhân `SNS` (hoặc `PRC`).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để giữ tính khách quan của tập kiểm tra (hold-out), tránh việc nhìn kết quả sequence 05 rồi chỉnh ngưỡng cho vừa khít (overfit).
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân có thể là (1) tráo ID giữa hai xe (ID swap) hoặc (2) nhảy vị trí box do gán nhãn sai/nhầm frame. Mở 1 lượt ảnh tại frame chuyển tiếp (nơi tốc độ tăng vọt) để xem box mang track ID đó có nhảy sang một chiếc xe khác hay không.
