---
name: beesky-verify
description: Thu bằng chứng nghiệm thu PR BeeSky theo tiêu chí trên commit hiện tại.
---
Đọc task và ghi lại git rev-parse HEAD. Với mỗi tiêu chí, chạy phép thử phù hợp trong môi trường test. Ghi lệnh hoặc thao tác, kết quả thực tế, đường dẫn báo cáo và SHA. Đánh dấu false nếu chưa chạy, lỗi hoặc thiếu quyền. Đối chiếu CI và review trên PR. Điền proof theo mẫu, giữ nguyên tên tiêu chí. Không tự tạo bằng chứng. Gọi check từ gốc repo rồi báo từng mục còn thiếu.
