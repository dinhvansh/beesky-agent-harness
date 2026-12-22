---
name: beesky-ui
description: Tìm lỗi hiển thị, popup bị che, thao tác bàn phím và lỗi chưa có kịch bản.
---
Dùng trang HTML tự chứa, đã duyệt, dữ liệu giả. Khai báo fixture trong task và chạy python "$H/harness.py" explore. Mở ảnh trong BEESKY_STATE/explore. Thử lại bằng python tests/ui_lab.py ./state/lab từ gốc Harness.
1. Mỗi màn hình quan sát nhãn, thứ tự thao tác và điểm cuối của danh sách. So sánh ảnh trước và sau khi bấm. Kiểm tra focus, Escape, cuộn và nút bị che.
2. Dùng capture với scenario.py đã được duyệt cho ứng dụng. Thử ít nhất một ca ngoài luồng theo nghiệp vụ như mất mạng, bấm hai lần hoặc đổi vai trò trong sandbox. Xác minh trạng thái sau tải lại.
3. Với từng lỗi ghi kích thước, điều kiện đầu, bước tái hiện, kỳ vọng, thực tế và ảnh. Lưu nhận xét visual và exploratory trong proof. Nếu không xem được ảnh hoặc thiếu môi trường, báo BLOCKED.
4. Không sửa CSS của ứng dụng từ trình duyệt để che lỗi. Sửa mã nguồn, tạo commit và chạy lại.
