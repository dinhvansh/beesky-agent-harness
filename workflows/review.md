# Quy trình một PR

1. Chốt task với chủ dự án và giữ bản đã duyệt ngoài nhánh thay đổi. Dùng một task cho một PR.
2. Tạo nhánh, viết ca tái hiện lỗi rồi sửa. Chạy lại ca lỗi và các luồng liên quan. Commit phần việc của mình.
3. Mở PR nháp. Đợi CI đúng commit. Thu bằng chứng theo skills/verify/SKILL.md và nhờ người khác review.
4. Chạy check từ thư mục gốc. Nếu còn lỗi, sửa đúng nguyên nhân. Khi HEAD đổi, chạy lại kiểm thử và yêu cầu review lại. Nếu cùng lỗi lặp hai lần, ghi nguyên nhân và bàn giao để tránh chạy vòng lặp.
5. Đối chiếu trạng thái GitHub, hồ sơ đã duyệt và kết quả thật. Người có quyền quyết định merge. Phát hành là bước riêng.
6. Lưu bàn giao vào state/handoff.md. Nếu cần hoàn tác, tạo PR revert đúng commit sau khi kiểm tra phụ thuộc. Giữ nguyên công việc khác.
