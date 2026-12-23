# Chặn lộ thông tin xác thực

Cài Git, Python 3.11+, BeeSky từ nguồn đã duyệt và Gitleaks CLI 8.28.0 vào PATH của terminal lẫn Git client. CI dùng bản Linux x64 có kiểm tra SHA-256. Dùng môi trường riêng. Từ gốc dự án chạy các lệnh sau.

    beesky secrets staged
    beesky secrets history
    beesky secrets install

Hai lệnh đầu chỉ đọc. Lệnh cuối cài pre-commit và pre-push cho clone hiện tại. Kiểm tra cả hai trước khi ghi. Nếu có hook khác hoặc core.hooksPath, giữ nguyên và tích hợp thủ công với hệ thống hiện có. Gọi beesky secrets staged ở pre-commit và beesky secrets history ở pre-push. Hook push do BeeSky tạo đọc thêm SHA từ stdin. Không chuyển tiếp log thô. Muốn gỡ, chỉ xóa hai hook do BeeSky tạo sau khi đối chiếu nội dung.

- Staged đọc index kể cả khi file ngoài đĩa đã đổi. History đọc HEAD và mọi ref có trong clone, kể cả commit đã xóa file. Trước khi public cần clone đầy đủ và cập nhật nhánh, tag. Bản clone nông bị chặn.
- security và check đọc các commit thuộc base..HEAD. Chạy history riêng trước khi công khai hoặc khi nghi có rò rỉ cũ. CI của BeeSky chạy history trước các test. Khi dùng ở repo khác, thêm bước cài công cụ đã duyệt, checkout fetch-depth 0 và chạy beesky secrets history. Đặt job là required check trong quy tắc nhánh nếu muốn bắt buộc. Local hook có thể bị bỏ qua.
- Mã 2 nghĩa là bị chặn. Xem loại lỗi và mã commit rút gọn. Với scan-incomplete, kiểm tra PATH, phiên bản, quyền đọc Git và độ sâu clone. Gitleaks dùng luật mặc định, không lấy cấu hình bỏ qua của dự án. File trên 16 MiB cần xử lý riêng. Lịch sử đã lộ vẫn bị chặn sau khi đổi khóa. Đừng tự viết lại lịch sử dùng chung.
- Kết quả chỉ áp dụng cho dữ liệu Git đã đọc. Không bao phủ log CI, artifact, dịch vụ ngoài, file chưa stage, mọi biến thể mã hóa hoặc mọi mẫu khóa. Không thay thế hồ sơ security và review độc lập.

## Playwright

Trong webServer.env chỉ khai báo giá trị cần cho test, ví dụ `env: { PORT: "4100" }`. Chạy trong môi trường test giới hạn biến từ tiến trình cha. Tránh sao chép process.env. Ghi báo cáo ngoài repo. Không commit file pw-output*.json, test-results/, blob-report/, playwright-report/, trace.zip hoặc file .env thật. Guard kiểm tra cả báo cáo đổi tên có dấu hiệu chứa môi trường. Soát riêng trước khi chia sẻ ảnh, trace hoặc artifact.

## Nếu đã đẩy khóa

1. Thu hồi hoặc đổi tại dịch vụ cấp khóa ngay. Cập nhật client bằng kho bí mật. Không thử khóa, dán giá trị vào ticket, hoặc đưa báo cáo thô cho bot.
2. Kiểm kê các biến khác trong cùng báo cáo. Rà nhật ký sử dụng, quyền và hoạt động bất thường từ lúc lộ đến lúc thu hồi. Ghi thời gian và phạm vi đã xác minh.
3. Chặn nguồn phát sinh, xóa file khỏi bản hiện tại, kiểm tra bản sao, log và artifact. Phối hợp chủ repo nếu cần xử lý lịch sử và cache. Không tự force push.
4. Chạy lại với dữ liệu giả. Bàn giao mã commit và phần chưa xác minh. Chỉ đóng sự cố sau khi chủ hệ thống xác nhận thu hồi và rà soát tác động.
