# Bàn giao dự án

Đọc AGENTS.md và ROADMAP.md khi bắt đầu phiên. Xác nhận nhánh mặc định, PR, HEAD và kết quả Actions trước khi sửa. Issue mô tả tiêu chí và phạm vi. PR phải liên kết issue, nêu thay đổi, bằng chứng, giới hạn và cách hoàn tác. Chỉ đóng issue khi các tiêu chí đều đạt.

Mã nguồn chạy từ gốc repo. harness.py gọi core.py để kiểm tra Git, security_gate.py để xét hồ sơ và browser.py để thu ảnh cùng trace. services.py cung cấp truy vấn qua REST và MCP. CI kiểm thử bộ khung bằng fixture, không đánh giá bảo mật của ứng dụng khác.

Chạy test theo README. Khi CI đỏ, lưu ca tái hiện trước khi sửa rồi chạy lại cả nhóm bị ảnh hưởng. Sau hai lần không tiến triển, ghi nguyên nhân và phần còn thiếu. Không chạy vòng lặp nền, không tự sử dụng khóa dịch vụ hoặc ghi ERP. Giữ hồ sơ từng dự án ngoài nhánh PR. Dùng templates/handoff.md để bàn giao từng việc.

Mốc đầu là mã từ bản 0.3. Ưu tiên xác minh bằng chứng, ranh giới quyền và kiểm tra giao diện. Chỉ dùng sandbox có dữ liệu giả cho pilot. Merge không phát hành hay triển khai.
