---
name: beesky-review
description: Review độc lập và xử lý phản hồi dựa trên bằng chứng.
---
Đọc yêu cầu, diff và test trước khi đọc kết luận của tác giả. Tìm thay đổi hành vi ngoài phạm vi, lỗi quyền, trạng thái lỗi và ảnh hưởng tương thích.
1. Với từng nhận xét, nêu vị trí, hành vi quan sát, hệ quả và cách kiểm chứng độc lập. Ưu tiên lỗi có tác động rõ ràng.
2. Khi nhận phản hồi, tái hiện trước khi sửa. Nếu bằng chứng trái với nhận xét, trả lời bằng ca kiểm thử cụ thể. Khi đúng, thêm ca hồi quy và sửa từng nguyên nhân.
3. Đối chiếu approval trên đúng HEAD. Không dùng review trên commit cũ, review bị thu hồi hoặc của tác giả. Gọi check với github=true và cấu hình do chủ dự án quản lý.
4. Bàn giao danh sách còn mở, mức độ, SHA và rủi ro cần chủ dự án quyết định. Không tự merge.
