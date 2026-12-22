# Kết quả kiểm tra demo

- Python 3.12, Chromium 158 headless, Playwright. 11 kiểm thử đơn vị đạt.
- Ba ảnh PNG được chụp sau khi thử bốn nút, đổi checkbox bằng chuột rồi nhấn Space. Cả ba hiển thị 4/6 với hai mục thiếu CI và review. Trên mobile các nút xuống dòng và cần cuộn. Không thấy chữ bị che. Đây là mô phỏng kích thước, chưa thử thiết bị vật lý.
- Đã sửa lỗi demo v0.1 chọn sai checkbox và thêm kiểm tra nội dung cảnh báo review.
- Git tạm, REST 401 và 200, CLI, bot gọi REST, MCP stdio list_tools và call_tool đều đạt. SDK MCP phát cảnh báo Pydantic về lifespan nhưng lệnh vẫn thành công.
- Thiếu manifest ban đầu trả BLOCKED. Thay đổi PNG trả FAILED. Xóa trace trả BLOCKED.
- Các ảnh là ví dụ minh họa. Không đưa trace vào gói. Có thể tái hiện bằng tests/integration.py. Chưa chạy trên E-Office, Paperclip hay tài khoản bot bên ngoài.
