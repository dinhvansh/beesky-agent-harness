---
name: beesky-security
description: Kiểm chứng nguồn báo cáo bảo mật, quyền người dùng và quyền công cụ AI.
---
Lập danh sách dữ liệu cần bảo vệ, ranh giới truy cập, vai trò và tác động khi sai. Chỉ dùng dữ liệu giả.
1. Kiểm tra hồ sơ đến từ công việc CI đã xác minh. Đối chiếu mã repo, HEAD, phạm vi, thời gian và trạng thái hoàn tất của từng công cụ.
2. Đọc SECURITY-GATE.md. Dùng import-reports cho báo cáo tương thích. Kiểm tra bốn nhóm thủ công. Không gửi secret, trace hay nội dung log gốc tới bot.
3. Chạy security và check. High và Critical phải xử lý trước khi bàn giao. Medium cần giải quyết hoặc có phê duyệt còn hạn của người có quyền. Thiếu nguồn hoặc bản dựng tương ứng thì BLOCKED.
4. Nêu rõ phạm vi chưa kiểm tra, quyền nào còn dư và bằng chứng khắc phục. Không tự ký duyệt.

Trước commit chạy beesky secrets staged. Trước khi công khai chạy beesky secrets history với clone đầy đủ. Xem docs/SECRET-GUARD.md. Không sao chép toàn bộ môi trường vào cấu hình test. Khi phát hiện lộ khóa, dừng push, báo chủ hệ thống thu hồi và soát nhật ký. Chỉ báo loại lỗi và commit.
