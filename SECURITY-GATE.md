# Kiểm tra hồ sơ bảo mật · 0.3

Mở terminal trong thư mục beesky rồi chạy python security_demo.py. Máy cần Git và Python 3.12. Trên Windows có thể dùng py -3.12 security_demo.py. Demo chạy bảy ca giả lập trong repo tạm, không gọi dịch vụ AI, không cần trình duyệt.

## Hồ sơ cho một commit

Người phụ trách bảo mật tạo thư mục security bên trong BEESKY_STATE ở ngoài repo. Chép templates/audit.json vào đó. Điền id khớp task.json, head lấy từ git rev-parse HEAD. Dùng tài khoản duyệt độc lập và chỉ đánh dấu approved khi đã đối chiếu bằng chứng. Không trao quyền ghi hồ sơ cho bot hoặc nhánh PR.

| Tệp trong security | Phạm vi cần đối chiếu |
|---|---|
| sast.txt | Kết quả phân tích mã tĩnh, phạm vi và các phần bị bỏ qua |
| dependencies.txt | Báo cáo thư viện và phiên bản từ CI |
| secrets.txt | Báo cáo đã ẩn toàn bộ giá trị nhạy cảm |
| access.txt | Đăng nhập, vai trò, phạm vi dữ liệu và kiểm tra phía máy chủ |
| privacy.txt | Quyền xem log, ảnh và trace, thời hạn lưu, dữ liệu gửi ngoài |
| infrastructure.txt | Cấu hình dịch vụ, môi trường chạy và quyền triển khai |
| agent.txt | Công cụ được cấp, xác nhận thao tác, môi trường tách biệt và quyền ghi hồ sơ |

Dùng bản báo cáo văn bản đã lọc, tối đa 8 MiB mỗi tệp. Nếu hạng mục không áp dụng, người duyệt ghi căn cứ và phạm vi đã xem xét trong báo cáo tương ứng. Không dùng tệp trống. Giữ bằng chứng gốc trong CI hoặc kho riêng có lịch sử phiên bản.

Ở từng mục checks, điền source là mã lần chạy CI hoặc mã biên bản, completed là true sau khi thực sự kiểm tra. Trường sha256 dùng chuỗi hex chữ thường của đúng tệp sau khi lọc. Đứng trong thư mục security rồi chạy lệnh sau để xem từng giá trị.

    python -c "import hashlib,pathlib; [print(p.name,hashlib.sha256(p.read_bytes()).hexdigest()) for p in pathlib.Path('.').glob('*.txt')]"

Điền open_count và danh sách open các vấn đề chưa đóng. Mỗi vấn đề có id riêng trong nhóm và severity chữ thường. Ví dụ cho một phát hiện Medium có ngoại lệ, thay thông tin mẫu và dùng ngày hết hạn thật theo UTC.

    {"id":"SEC-17","severity":"medium","exception":{"by":"risk-owner","reason":"Có biện pháp tạm thời đã kiểm tra","ticket":"RISK-17","until":"2027-01-15"}}

## Đọc kết quả

Chạy từ gốc repo với môi trường như README. Lệnh đầu chỉ xét bảo mật. Lệnh sau xét cả phạm vi thay đổi, CI, review và UI.

    python "$H/harness.py" security
    python "$H/harness.py" check

- BLOCKED (2) khi thiếu hồ sơ, sai commit, sai mã việc, sai cấu trúc hoặc chưa kiểm tra. Khi thiếu dữ liệu, số đếm chỉ phản ánh phần đã đọc được.
- FAILED (1) khi còn Critical hoặc High, Medium chưa có ngoại lệ hợp lệ, sai mã băm, thiếu phê duyệt hoặc trùng tên người viết và người duyệt.
- REVIEW_READY (0) khi đủ hồ sơ để xem xét. Low vẫn cần theo dõi trong hệ thống quản lý việc. Không tự động merge hoặc deploy.

Nếu có cả mục chặn và mục lỗi thì BLOCKED được ưu tiên. Trong check, trường security cho biết kết quả riêng khi dữ liệu đầu vào đầy đủ. Với CI muốn ngăn merge, quản trị repo phải cài bước check bắt buộc trên hạ tầng tin cậy.

## Giới hạn

Bản 0.4 đọc được ba định dạng qua import-reports, xem docs/OPERATOR.md. Lệnh security chỉ xét hồ sơ. Lệnh check có thể đối chiếu GitHub nếu được cấu hình. Công cụ không xác thực chữ ký của scanner, danh tính người phê duyệt ngoại lệ hoặc nguồn artifact một cách độc lập. Nếu cùng một bên có thể sửa cả báo cáo và manifest thì mã băm không bảo đảm nguồn gốc. Đối chiếu với nguồn CI độc lập. Các tệp trong evidence là dữ liệu kiểm thử bộ khung, không phải kết quả audit của một ứng dụng.

## Phòng ngừa trước khi đẩy code

Xem [cách cài hook, quét lịch sử và xử lý sự cố](docs/SECRET-GUARD.md).
Cần Gitleaks CLI 8.28.0 trong PATH để chạy security, check và bộ test.

## Lưu trữ dữ liệu

Chạy `beesky persistence` sau prepare. Hồ sơ lưu trữ và khôi phục bắt buộc cho cả security và check. Xem [cách chuẩn bị bằng chứng](docs/PERSISTENCE.md).
