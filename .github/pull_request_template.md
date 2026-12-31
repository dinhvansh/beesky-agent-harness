## Phạm vi và issue

## Tiêu chí và bằng chứng trên HEAD

- [ ] Đã đối chiếu workflow với issue và chạy test liên quan
- [ ] Đã ghi rõ kết quả UI hoặc lý do không áp dụng
- [ ] Đã rà soát quyền, dữ liệu và báo cáo bảo mật
- [ ] Nếu có ghi dữ liệu nghiệp vụ, đã đối chiếu bản ghi DB sau khi thay container và thử lỗi ghi. Nếu di chuyển dữ liệu, có bằng chứng khôi phục, đối soát và chạy lại an toàn. Nếu không áp dụng, ghi lý do.
- [ ] Với ứng dụng có dữ liệu cần giữ, đã xác minh backup tự động độc lập, cảnh báo lỗi hoặc quá hạn và kết quả phục hồi thử so với RPO/RTO.
- [ ] Đã nêu hạn chế và cách hoàn tác
- [ ] Đã nêu code có thể dùng lại, lý do dependency/abstraction mới (nếu có)

## Review (người duyệt độc lập xác nhận, không phải tự duyệt)

- HEAD được xem:
- Kết quả Codex review hoặc lý do đang chờ:
- Simplicity (cảnh báo/phần bỏ qua và cách xử lý):
- Finding chặn, bằng chứng sửa và review lại:

Checklist tự khai không thay thế GitHub approval hoặc CI.

## Bàn giao

Ghi rõ phần còn thiếu. Không đính kèm thông tin xác thực, log thô hoặc dữ liệu thật.
