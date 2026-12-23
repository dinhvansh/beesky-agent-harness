---
name: beesky-scenarios
description: Biến tiêu chí thành kịch bản có dữ liệu đầu vào, bước thực hiện và kết quả đo được.
---
Với task nghiệp vụ, chạy beesky plan và chỉnh plan.json của task. Mỗi tiêu chí có hai dòng bắt buộc. Happy đi qua luồng thành công. Exception thay một điều kiện để kiểm tra lỗi, quyền hoặc biên. Điền actor, given, when, then. Không dùng câu chung như “hoạt động bình thường”. Nêu trạng thái cuối, số bản ghi hoặc nội dung người dùng quan sát được.

Thử thêm trường hợp phù hợp như bấm lặp, phản hồi chậm, đổi trạng thái từ tab khác, mất mạng hoặc tải lại. Lưu ca bổ sung trong kịch bản và tài liệu của dự án. Không gửi thông báo thật. Chọn một khẳng định có thể phát hiện lỗi ngay cả khi API trả thành công.

Chạy lại plan để kiểm tra độ phủ. SPEC_READY chỉ cho biết biểu mẫu đã đủ trường. Viết test, chạy thật, lưu đường dẫn bằng chứng từng tiêu chí trên đúng commit. Thiếu môi trường thì báo BLOCKED. Không dùng bản kế hoạch thay thế proof.
