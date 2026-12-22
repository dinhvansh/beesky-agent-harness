# BeeSky Agent Harness · Roadmap

Mục tiêu là cho người phụ trách nghiệp vụ xem luồng hoạt động và bằng chứng trước khi nghiệm thu. Mười thành phần dưới đây mô tả năng lực của hệ thống. Bảo mật, quyền truy cập, ngân sách và trách nhiệm phê duyệt áp dụng cho cả mười.

| Thành phần | Bản 0.4 | Bước tiếp theo |
|---|---|---|
| Context Engineering | context đọc task, quyết định, phiên trước và phát hiện SHA cũ | Ngữ cảnh theo dự án [#5](https://github.com/dinhvansh/beesky-agent-harness/issues/5) |
| Rules & Instructions | AGENTS.md và quy tắc phân vai được đọc thủ công | Tách chính sách được bảo vệ khỏi PR, #1 |
| Skills | 8 skill CLI và MCP, định tuyến theo loại việc và lỗi | Bổ sung kiểm tra ảnh theo #3 |
| Architecture Constraints | Quy tắc import Python và JS/TS, ngoại lệ có hạn | Kiểm tra phụ thuộc module, #4 |
| Development Workflow | Quy trình PR, biểu mẫu và CI | Thử với Paperclip, #7 |
| Testing | 38 unit test, Git tạm, Playwright ba kích thước, MCP, REST và lab dropdown | Thử thêm ca ngoài kịch bản, #3 |
| Feedback Loop | checkpoint dừng hai lần lỗi lặp | Gắn lỗi với kiểm thử hồi quy, #6 |
| Code Review | Có thể đối chiếu GitHub theo PR, HEAD và reviewer tin cậy | Xác thực người duyệt trên GitHub, #1 và #6 |
| Memory | session.json, handoff và quyết định theo việc | Quyết định kiến trúc và khôi phục phiên, #5 |
| Quality Gates | Kiểm tra hồ sơ và nhập 3 định dạng báo cáo đã có | Tự thu và đối chiếu báo cáo với CI, #1 và #2 |

## Thứ tự thực hiện

P0 hoàn thành trước pilot. P1 mở rộng tích hợp và nghiệm thu. Các issue dưới đây chỉ đóng khi có bằng chứng trên commit tương ứng.

- [#1 · P0 · Kiểm chứng nguồn báo cáo bảo mật và kết quả CI](https://github.com/dinhvansh/beesky-agent-harness/issues/1)
- [#2 · P0 · Tự động thu báo cáo bảo mật từ CI](https://github.com/dinhvansh/beesky-agent-harness/issues/2)
- [#3 · P0 · Kiểm thử khám phá UI và đánh giá ảnh](https://github.com/dinhvansh/beesky-agent-harness/issues/3)
- [#4 · P0 · Kiểm tra ràng buộc kiến trúc theo dự án](https://github.com/dinhvansh/beesky-agent-harness/issues/4)
- [#5 · P1 · Ngữ cảnh dự án, quyết định và bàn giao phiên](https://github.com/dinhvansh/beesky-agent-harness/issues/5)
- [#6 · P1 · Đóng vòng phản hồi và review độc lập](https://github.com/dinhvansh/beesky-agent-harness/issues/6)
- [#7 · P1 · Kiểm chứng tích hợp Paperclip và bot](https://github.com/dinhvansh/beesky-agent-harness/issues/7)
- [#8 · P1 · Pilot E-Office trên môi trường thử](https://github.com/dinhvansh/beesky-agent-harness/issues/8)

## Điều kiện trước khi nhân rộng

Hoàn thành pilot trên dữ liệu giả. Chứng minh Harness chặn được một lần bàn giao thiếu kiểm thử UI, một báo cáo sai commit và một lỗi quyền chưa xử lý. Chủ dự án quyết định UAT và triển khai riêng. Không tự kích hoạt agent theo lịch.
