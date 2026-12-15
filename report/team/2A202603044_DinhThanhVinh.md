# Báo cáo cá nhân — DinhThanhVinh-2A202603044

## 1. Thông tin thành viên

- Họ tên: Đinh Thành Vinh
- MSSV: `2A202603044`
- Email: `26ai.vinhdt2@vinuni.edu.vn`
- Bí danh & vai trò trong nhóm: `P2` — Người chạy lệnh (`labkit`, `fusion_checks_l2.py`, luật nhánh B, giữ tên tệp; phụ trách `sequence_02`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: Đề xuất `moving_px: 6.0` (ở `sequence_02` sạch, chênh lệch `moving - static` theo camera tối đa chỉ `1.46 px`, nên `6.0 px` tách sạch nhiễu và bắt gọn `9.7 px` ở `sequence_03` `cam05`) và thêm 2 luật nhánh B (`floating`, `point_drop`).
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): Kiểm chứng `sequence_02` (0 cờ) tại frame `10` / track `2` / `cam01` (xe đỗ `1.61 px`, trung vị `cam01` `1.70 px`) và track `7` / `cam05` (xe chạy `1.97 px`, trung vị `cam05` `2.50 px`) — xác nhận `sequence_02` sạch thật, không phải do ngưỡng lỏng. Sau tag `lock-d27`, chạy hold-out `sequence_05` và xác nhận `3/3` cờ đúng: `calib_step` trên `cam01` f12–19 (`0.75°`, xe đỗ `T1` `13.40 px` vs xe chạy `T7` `12.41 px`) và ID swap `T3 ↔ T8` tại f15 trên `cam03` (`95`/`91 m/s`).
- Một lần đổi ý khi thấy số liệu mới: Ban đầu nghi `sequence_02` có `0` cờ là do `calib_min_frames = 3` quá chặt, nhưng khi kiểm bảng trung vị từng camera (`1.60–3.06 px`) thì thấy độ lệch hoàn toàn dưới `0.18°`, nên giữ nguyên ngưỡng.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: Nhìn cột chênh lệch `xe chạy - xe đỗ` theo từng camera và biến thiên theo thời gian (calibration tạo bước nhảy đồng loạt cho mọi xe từ một frame cố định).

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`: `scripts/fusion_checks_l2.py` (thêm `floating` và `point_drop`), `ket-qua/track_health_01..04.csv`, `ket-qua/flags_02.csv`, `ket-qua/flags_holdout.csv` (chạy đúng 1 lần sau tag `lock-d27`, xác nhận `3/3` cờ đúng), `ket-qua/audit_log.csv` (`6` lượt của `P2`: `2` lượt kiểm mẫu sạch `sequence_02` + `4` lượt kiểm chứng hold-out `sequence_05`).

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi đồng bộ thời gian (timestamp offset) giữa cảm biến camera và LiDAR, mã nguyên nhân `SNS` (chấp nhận cả `PRC`).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để đảm bảo đánh giá công bằng hiệu năng thật của bộ ngưỡng trên dữ liệu chưa từng thấy, tránh thiên lệch hậu nghiệm.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Có thể do ID swap giữa hai xe đứng gần nhau hoặc lỗi gán tọa độ box ở một frame. Chỉ cần mở 1 frame ngay tại thời điểm nhảy tốc độ để kiểm tra ID đó đang nằm trên xe nào.
