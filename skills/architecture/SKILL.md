---
name: beesky-architecture
description: Duyệt ranh giới module, phụ thuộc và ngoại lệ kiến trúc.
---
Đọc quyết định kiến trúc gần nhất và diff. Vẽ luồng gọi từ UI qua hook, adapter đến API. Ghi cách phân lớp thực tế của dự án trước khi đề nghị thay đổi.
1. Chọn quy tắc glob và deny trong architecture.json do chủ dự án cung cấp. Đặt architecture=true trong task.
2. Chạy python "$H/harness.py" architecture. Đối chiếu dòng báo lỗi với import. Chuyển phụ thuộc về lớp được phép. Với TS/JS kiểm tra thủ công alias, comment và re-export vì công cụ chỉ đọc mẫu văn bản.
3. Kiểm thử cả hành vi và giới hạn mới. Ngoại lệ phải chỉ rõ file, module, ticket, reviewer và ngày hết hạn. Không tự cấp ngoại lệ.

Trước khi thêm file, chạy beesky layout. Đọc docs/LAYOUT.md, kiểm tra module tương tự và thử --path. Với repo nhiều ứng dụng chỉ định --root cho từng phần. Chỉ bật --adopt theo quyết định của chủ dự án. Không tự di chuyển code cũ. Sau commit chạy beesky architecture và beesky check. Xem layout_warnings để xử lý file lớn và trùng lặp.
