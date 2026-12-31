---
name: beesky-review
description: Review độc lập và xử lý phản hồi dựa trên bằng chứng.
---
Đọc yêu cầu, diff và test trước khi đọc kết luận của tác giả. Tìm thay đổi hành vi ngoài phạm vi, lỗi quyền, trạng thái lỗi và ảnh hưởng tương thích.
1. Với từng nhận xét, nêu vị trí, hành vi quan sát, hệ quả và cách kiểm chứng độc lập. Ưu tiên lỗi có tác động rõ ràng.
2. Khi nhận phản hồi, tái hiện trước khi sửa. Nếu bằng chứng trái với nhận xét, trả lời bằng ca kiểm thử cụ thể. Khi đúng, thêm ca hồi quy và sửa từng nguyên nhân.
3. Đối chiếu kết quả Codex trên đúng HEAD (không cần GitHub human approval). Không dùng review trên commit cũ, review bị thu hồi hoặc bằng chứng tự khai. Gọi check với github=true và cấu hình do chủ dự án quản lý.
4. Bàn giao danh sách còn mở, mức độ, SHA và rủi ro cần chủ dự án quyết định. Chỉ merge khi CI, Codex review và quality gate đạt; không deploy.

5. Với phần mềm có dữ liệu cần giữ, đối chiếu quy tắc trong skill data. Kiểm tra DB sau khi thay container, đối soát migration, backup tự động ngoài máy deploy, cảnh báo và biên bản khôi phục thử. Thiếu bằng chứng thì báo BLOCKED trước phát hành, kể cả khi CI xanh.

## Đơn giản hóa trước khi bàn giao

1. Tác giả đọc lại diff, loại bỏ phần ngoài yêu cầu, code chết và lớp chỉ chuyển tiếp không có nhiệm vụ riêng. Chạy lại test hồi quy và cập nhật bằng chứng trên SHA mới.
2. Agent review độc lập đối chiếu mục simplicity của beesky check với diff. Tìm logic có sẵn, nhánh lồng nhau, thay đổi dependency và abstraction dư thừa kể cả khi không có cảnh báo. Kiểm tra thủ công phần bỏ qua hoặc chưa phân tích được.
3. Ghi vị trí, phương án đơn giản hơn hoặc lý do giữ nguyên và test xác nhận trong nhận xét review. Không tách hàm hay gộp nghiệp vụ chỉ để giảm chỉ số.

4. Khi simplicity_gate có items, agent review ghi từng kết luận và bằng chứng theo docs/SKILLS.md; thiếu hoặc sai digest không được bàn giao. Nếu dùng GitHub, giữ bằng chứng trong hồ sơ và đối chiếu Codex review đúng HEAD; không yêu cầu receipt trong human approval. Không dùng ngưỡng để buộc chia hàm hoặc lớp.
