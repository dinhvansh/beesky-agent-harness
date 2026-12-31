# BeeSky 0.5 · Cài một lần cho dự án

## 1. Cài trên máy chạy agent

Cần Git và Python 3.11 hoặc 3.12. Dùng môi trường ảo riêng, bên ngoài repo ứng dụng. Chỉ cài bản đã kiểm tra. Nếu đã clone, có thể thay đường dẫn Git bằng dấu chấm khi đứng tại gốc bản clone.

Windows PowerShell

    py -3.12 -m venv "$HOME\beesky-env"
    & "$HOME\beesky-env\Scripts\Activate.ps1"
    python -m pip install "git+https://github.com/dinhvansh/beesky-agent-harness.git@main"
    python -m playwright install chromium
    beesky --version

Linux hoặc macOS

    python3 -m venv "$HOME/beesky-env"
    source "$HOME/beesky-env/bin/activate"
    python -m pip install "git+https://github.com/dinhvansh/beesky-agent-harness.git@main"
    python -m playwright install chromium
    beesky --version

Lệnh cài lấy main tại thời điểm chạy. Để tái lập, thay main bằng SHA đã duyệt. Mở Codex từ shell có môi trường đang hoạt động hoặc thêm thư mục chứa beesky vào PATH của client. Không cần cài lại mỗi phiên. Nếu muốn thử trước, chạy beesky lab bên ngoài repo và mở đường dẫn HTML được in cuối cùng.

## 2. Thiết lập tại repo đích

    beesky init --dry-run
    beesky init
    beesky doctor
    git status --short

- .beesky/project.json lưu base và các dấu hiệu công nghệ nhận diện được ở gốc, frontend, backend. Dùng --base origin/develop lúc init nếu cần. Với repo mới hãy tạo commit đầu tiên trước khi kiểm thử.
- AGENTS.md được nối thêm một khối có đánh dấu. Dùng --claude để bổ sung CLAUDE.md. Có thể chạy lại mà không nhân đôi. Khi nâng cấp BeeSky, chạy lại `beesky init --dry-run` rồi `beesky init` (thêm `--claude` nếu dùng CLAUDE.md). Bộ cài bổ sung quy tắc lưu dữ liệu vào khối cũ, giữ nguyên nội dung trước đó và dừng nếu mục này đã được tùy chỉnh. Kiểm tra diff rồi mở lại phiên agent. `beesky context` cũng trả về `persistence_rule` cho task cũ. Đây là hướng dẫn bắt buộc khi review. Lệnh check không tự kết nối hay xác minh DB đích. Chỉ dùng --no-mcp nếu muốn bỏ qua cấu hình MCP khi khởi tạo.
- .codex/config.toml đăng ký máy chủ stdio tên beesky trong repo. Nếu xung đột, init dừng trước khi ghi. Xem thiết lập trong [tài liệu Codex MCP](https://developers.openai.com/codex/mcp/). Chỉ tin cậy repo anh đã kiểm tra. Không tự chỉnh cấu hình tài khoản.
- Xem lại cả tệp chưa được Git theo dõi. Commit riêng các tệp thiết lập đã duyệt trước khi mở nhánh tính năng. Nếu repo bỏ qua .codex, từng máy cần chạy init. Mở phiên Codex mới và kiểm tra bằng codex mcp get beesky. Doctor kiểm tra cấu hình cục bộ, không khẳng định client đang kết nối.

## 3. Giao việc

Ví dụ lời giao việc cho agent

> Sửa dropdown phòng ban bị cắt trên mobile. Chỉ sửa frontend/requests/. Kiểm tra ở 390 px, Escape đóng danh sách và desktop vẫn hoạt động. Dùng BeeSky và trả đường dẫn báo cáo. Không deploy.

Agent đọc quy tắc và chạy các lệnh tương ứng. Khi cần xác minh thủ công trên nhánh tính năng, dùng ví dụ sau.

    beesky start EO-42 --goal "Sửa dropdown phòng ban" --allow frontend/requests/ --criterion "Danh sách không bị cắt ở 390 px" --criterion "Escape đóng danh sách" --criterion "Desktop vẫn chọn được"
    beesky context
    beesky skills --name ui

Tên tác giả lấy từ git config user.name hoặc --author. Mặc định phải kiểm tra giao diện. Chỉ thêm --no-ui nếu thực sự không có UI. Mỗi mã việc dùng một lần trong bản clone. Lệnh beesky use EO-42 chọn lại việc trên nhánh hiện tại. Dùng mã riêng cho các nhánh chạy đồng thời. Không dùng chung một mã giữa các nhánh có người thao tác song song.

## 4. Thu bằng chứng và bàn giao

Sau khi sửa, kiểm thử và commit, chạy beesky prepare. Lệnh này gắn HEAD vào biểu mẫu trống, không tự khai đạt. Khi HEAD đổi, bản trước được lưu vào thư mục previous-* và các kết quả duyệt bị đặt lại. Lệnh in thư mục hồ sơ. Giữ ảnh cũ riêng trước khi chụp lại. Để đọc lại đường dẫn, dùng beesky use EO-42.

Đặt kịch bản đã kiểm tra và các báo cáo có thật vào thư mục task theo [quy trình](OPERATOR.md) và [hồ sơ bảo mật](../SECURITY-GATE.md). Sử dụng beesky thay cho python "$H/harness.py" với lệnh cùng tên. Ví dụ beesky capture yêu cầu scenario.py đã duyệt và ứng dụng test chạy được. Không chạy script lạ. Bản CLI mới quản lý state theo nhánh và dùng BEESKY_HOME, khác với BEESKY_STATE dùng cho harness.py cũ.

    beesky check
    beesky checkpoint
    beesky report

Chạy checkpoint một lần mỗi lượt sửa. Nếu stop=true thì dừng để xem lại nguyên nhân. Report tạo HTML cục bộ, kể cả khi thiếu bằng chứng. Mã thoát 0 đủ hồ sơ để đối chiếu, 1 có lỗi, 2 bị chặn. Báo cáo không thay thế việc xem ảnh và phê duyệt. Không tự chạy agent, không gửi dữ liệu lên dịch vụ AI, không deploy.

Hồ sơ nằm ngoài working tree trong thư mục .beesky của người dùng, phân theo đường dẫn bản clone và mã việc. Có thể đặt BEESKY_HOME riêng ngoài repo trước khi dùng, nhất quán cho CLI và MCP. Đây là lưu trữ cục bộ, không phải nơi quản lý quyền duyệt độc lập. Client MCP đọc việc hiện tại mỗi lần gọi beesky_check. Nếu dùng API dài hạn, khởi động lại khi đổi task.

## Gỡ khỏi dự án

Đóng phiên đang chạy. Xem lại diff, xóa riêng khối giữa hai marker beesky trong AGENTS.md và CLAUDE.md, phần mcp_servers.beesky trong .codex/config.toml và tệp .beesky/project.json nếu không còn dùng. Không xóa thiết lập khác. Giữ hồ sơ cần lưu theo quy định dự án.

## Bảo toàn dữ liệu khi deploy

Với ứng dụng có dữ liệu cần giữ, dùng `beesky start` kèm `--persistent`. Xem [hướng dẫn kiểm tra DB và backup](PERSISTENCE.md) trước khi giao việc. Với task cũ chạy lại `beesky prepare` để bổ sung mẫu đánh giá.
