---
name: beesky-access
description: Phân tích vai trò, phạm vi dữ liệu và điều kiện cho phép thao tác.
---
Tạo ma trận mỗi dòng là một tổ hợp vai trò, quan hệ sở hữu, đơn vị, trạng thái và thao tác. Ghi kết quả cho phép, từ chối hoặc chưa xác nhận kèm nguồn. Xử lý riêng người kiêm nhiều vai trò, ủy quyền hết hạn và người đã chuyển đơn vị.

Kiểm tra bằng tài khoản thử đã cấp. Đối chiếu việc hiển thị nút với kết quả thực tế được ghi nhận ở ứng dụng, dịch vụ và nhật ký. Với ca từ chối, xác minh dữ liệu và lịch sử không bị thay đổi ngoài bản ghi kiểm toán được yêu cầu. Không suy ra quyền từ việc nút bị ẩn.

Bàn giao ma trận đã lọc dữ liệu cá nhân. Đưa các ô chưa quyết định vào questions của plan. Cần tối thiểu một ca hợp lệ và một ca bị từ chối cho từng quyền mới.
