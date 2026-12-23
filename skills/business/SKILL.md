---
name: beesky-business
description: Làm rõ mục tiêu, quy tắc và điểm chưa quyết định trước khi sửa nghiệp vụ.
---
Đọc context, issue và tài liệu do dự án kiểm soát. Lập danh sách quy tắc theo mã, nguồn và phiên bản. Mỗi quy tắc ghi ai được làm gì, trong trạng thái nào, điều kiện, dữ liệu thay đổi, tác động bên ngoài và cách nhận biết thành công.

Ví dụ với yêu cầu “gửi lại phiếu”, tách trường hợp người tạo sửa phiếu đã trả về và trường hợp giao diện thử lại sau khi mất kết nối. Đối chiếu số bản ghi, lịch sử và số thông báo mong đợi. Không tự quyết định thay chủ nghiệp vụ.

Chạy beesky plan. Ghi điều đã xác nhận cùng nguồn vào confirmed, giả định dễ đảo ngược vào assumptions. Đưa câu hỏi còn ảnh hưởng tới tiền, quyền, người duyệt hoặc dữ liệu vào questions. Mỗi câu nêu hai kết quả khác nhau và người quyết định. Hỏi nhóm nhỏ nhất đang chặn công việc. Sau xác nhận cập nhật quyết định của đúng dự án, tạo ca ngoại lệ, chạy lại plan.
