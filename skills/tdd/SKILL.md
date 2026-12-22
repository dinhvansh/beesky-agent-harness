---
name: beesky-tdd
description: Viết hành vi kiểm chứng được trước khi sửa tính năng hoặc lỗi.
---
Lấy tiêu chí có tác động lớn nhất. Viết một test kích hoạt cùng giao diện với người dùng. Ví dụ mở danh sách phòng ban ở 390px và kiểm tra cạnh phải từng lựa chọn.
1. Chạy riêng ca mới trên bản cũ. Chỉ chấp nhận bước đỏ khi lỗi đúng kỳ vọng. Thiếu dependency hoặc trình duyệt là BLOCKED.
2. Sửa ít nhất có thể và chạy đúng lệnh đó. Không đổi assertion, timeout hoặc dữ liệu chỉ để ca chuyển xanh.
3. Chạy các ca liền kề như đóng bằng Escape, viewport khác và khôi phục trạng thái sau lỗi. Lưu lệnh, kết quả trước và sau, commit và bằng chứng.
4. Tách refactor khỏi thay đổi hành vi. Với BeeSky chạy python -m unittest discover -s tests và python tests/ui_lab.py khi sửa giao diện.
