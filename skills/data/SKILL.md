---
name: beesky-data
description: Chuyển nghiệp vụ đã xác nhận thành mô hình dữ liệu có thể đối chiếu với hệ thống đang dùng.
---
Lấy lược đồ thật từ migration và hợp đồng API. Mỗi thực thể cần chủ sở hữu, khóa định danh, thuộc tính bắt buộc, danh sách trạng thái, thời hạn lưu và nguồn chuẩn. Phân biệt mã nghiệp vụ với khóa kỹ thuật. Ghi lực lượng quan hệ hai chiều và trường hợp liên kết có thể trống.

Kiểm tra bản ghi trùng, tham chiếu mồ côi, cập nhật đồng thời và thay đổi lịch sử. Với trường mới, xác định dữ liệu cũ lấy giá trị từ đâu. Dùng dữ liệu giả để kiểm chứng. Không ghi vào cơ sở dữ liệu thực.

Bàn giao ERD cho người đọc nghiệp vụ hoặc DBML cho người triển khai. Đính kèm bảng chênh lệch với cấu trúc hiện tại, tác động tới báo cáo, kế hoạch chuyển đổi và hoàn tác. Không tạo migration khi chủ sở hữu dữ liệu chưa xác nhận.
