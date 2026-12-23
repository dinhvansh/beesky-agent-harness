---
name: beesky-process
description: Mô hình hóa quy trình, điểm bàn giao, vòng trả lại và trạng thái hồ sơ.
---
Bắt đầu bằng bảng gồm trạng thái trước, sự kiện, vai trò, điều kiện, trạng thái sau, dữ liệu ghi, thông báo. Tách trạng thái lưu trữ khỏi trạng thái tạm như đang tải.

Chọn sơ đồ theo câu hỏi. Dùng activity cho logic rẽ nhánh, swimlane cho trách nhiệm, BPMN cho thông điệp giữa tổ chức và timer, state cho vòng đời một đối tượng, sequence cho giao tiếp dịch vụ. Dùng một định dạng chính, tránh sinh nhiều bản trùng.

Đi theo từng đường từ đầu đến cuối. Kiểm tra trạng thái không tới được, nhánh không có kết quả, vòng lặp không có điều kiện dừng, thao tác đồng thời và thông báo lặp. Mỗi đường quan trọng có mã tiêu chí và bài kiểm thử. Nếu thiếu quy tắc chuyển trạng thái, hỏi chủ nghiệp vụ.
