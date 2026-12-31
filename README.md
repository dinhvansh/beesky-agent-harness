# BeeSky Harness 0.6 · Kiểm tra trước khi bàn giao

[Roadmap](ROADMAP.md) · [Hướng dẫn bàn giao](docs/HANDOFF.md) · [Security Gate](SECURITY-GATE.md) · [CI](../../actions)

## Kiến trúc thư mục

Chạy `beesky layout` để nhận diện mô hình, xem vị trí đề xuất và kiểm tra đường dẫn trước khi thêm file. [Chọn quy tắc cho từng thư mục nguồn](docs/LAYOUT.md).

## Skill và phân tích nghiệp vụ

Bản 0.6 có 14 skill dùng chung. Chạy `beesky skills` để liệt kê, `beesky pack /path/to/skills.zip` để nhập gói riêng ngoài Git và `beesky context` để chọn theo task. Với nghiệp vụ cần xác nhận, thêm `--require-plan` khi tạo task rồi chạy `beesky plan`. [Cách nhập, chọn và kiểm tra độ phủ](docs/SKILLS.md).

## Dùng với Codex

Cài một lần trên máy có Git và Python 3.11+ trong môi trường Python riêng. Từ thư mục gốc bản clone BeeSky, chạy các lệnh sau.

    python -m pip install .
    python -m playwright install chromium
    beesky --version

Chuyển sang repo ứng dụng. Kiểm tra trước và sau khi khởi tạo.

    beesky init --dry-run
    beesky init
    beesky doctor

Xem diff và các tệp mới, commit riêng phần thiết lập. Mở phiên Codex mới ở repo đã tin cậy với lệnh beesky có trong PATH. Giao việc bằng ngôn ngữ tự nhiên. Hướng dẫn trong AGENTS.md giúp agent xác định việc, đọc skill và lập báo cáo. Kiểm thử nghiệp vụ, phê duyệt và quyền GitHub vẫn cần được thiết lập đúng cho từng dự án.

[Xem hướng dẫn 0.5 cho Windows, Linux và macOS](docs/START.md)

## Chạy từ mã nguồn

**Bắt đầu với lỗi mobile**. Sau khi cài môi trường bên dưới, chạy `python harness.py lab`. Mở đường dẫn HTML được in ở cuối để đối chiếu ảnh trước và sau. Kết quả dùng biểu mẫu công tác giả lập. Thư mục mặc định là beesky/state tính từ thư mục làm việc. Nên đặt BEESKY_STATE trỏ ra ngoài repo.

[Chạy quy trình 0.4](docs/OPERATOR.md) · [Nguồn skill và giấy phép](docs/SOURCES.md)

**Chạy thử kiểm tra hồ sơ** bằng `python security_demo.py`. Xem SECURITY-GATE.md để chuẩn bị bảy báo cáo bắt buộc cho mọi task, kể cả việc không có UI. Các tệp evidence/*-03.txt ghi kết quả lịch sử của bản 0.3. Xem Actions trên commit đang xét để biết kết quả hiện tại. Ảnh và trang demo UI được giữ từ v0.2.

Mở preview.html để thử bảng điều kiện minh họa. Để thấy trình duyệt thật hoạt động, dùng demo bên dưới. Mỗi tiến trình kiểm tra một repo và một công việc. Máy chạy kiểm thử tạo bằng chứng. CLI, MCP và REST đọc cùng một kết quả. Bot chỉ được đọc.

## Chạy thử trên máy riêng

Dùng Git và Python 3.12. Từ thư mục beesky trên Linux hoặc macOS chạy các lệnh sau. Trên Windows dùng py -3.12 và kích hoạt bằng .venv\Scripts\Activate.ps1.

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m playwright install chromium
    python tests/ui_lab.py state/lab
    python tests/pilot.py
    python harness.py demo
    python -m unittest discover -s tests
    python tests/integration.py

Nếu đã có Chromium tương thích, có thể đặt BEESKY_CHROME thành đường dẫn tuyệt đối tới tệp thực thi. Demo tạo repo tạm rồi xóa khi xong. Lần đầu thiếu ảnh nên BLOCKED, sau khi trình duyệt hoàn tất sẽ là REVIEW_READY. Hồ sơ bảo mật, CI và người duyệt trong demo là dữ liệu giả. Điểm 4/6 trên màn hình là trạng thái thử có chủ đích. Kiểm thử thành công khi phát hiện đúng hai mục thiếu. Kiểm thử tích hợp dùng cổng 8765.

## Kết nối dự án

Đặt bộ khung ở thư mục riêng ngoài repo. Ví dụ dưới đây giả định đã cài tại /opt/beesky và đã kích hoạt môi trường Python bên trên. Thay đường dẫn theo máy anh. Với hồ sơ cũ v0.1, thay cờ --base bằng BEESKY_BASE, gom task.json và proof.json vào BEESKY_STATE, thêm ui cùng hai trường nhận xét theo mẫu.

    export H=/opt/beesky
    export BEESKY_STATE=/srv/qa/EO-01
    export BEESKY_BASE=origin/main
    mkdir -p "$BEESKY_STATE"
    cp -n "$H"/templates/task.json "$H"/templates/proof.json "$BEESKY_STATE"/
    mkdir -p "$BEESKY_STATE/security"
    cp -n "$H"/templates/audit.json "$BEESKY_STATE/security/"
    cd /srv/project

1. Chủ dự án chốt task.json. Xem examples/task.json. allow là danh sách file chính xác hoặc thư mục kết thúc bằng dấu /. Mỗi tiêu chí là một tên duy nhất, dành riêng CI cho pipeline. Chỉ đặt ui=false nếu việc hoàn toàn không có giao diện. Giữ task đã duyệt và config ngoài quyền sửa của bot.
2. Kiểm tra nhánh đích đã cập nhật, commit thay đổi và giữ cây làm việc sạch. Công cụ so sánh từ merge-base đến HEAD. Đối chiếu đúng bản dựng test với SHA trước khi chạy.
3. Với UI, người kiểm thử viết BEESKY_STATE/scenario.py theo examples/scenario.py. Mẫu chỉ dành cho preview.html. Thay URL, thao tác và kỳ vọng bằng nghiệp vụ thật. Dùng dữ liệu giả, môi trường cô lập, không chạy script chưa review. Nếu chạy ca lỗi mạng có chủ đích, ghi nhận riêng vì bản này coi mọi HTTP >=400 hoặc lỗi console là lỗi. Chạy một phiên mỗi thư mục, sao lưu bằng chứng cũ trước khi chạy lại.

    python "$H/harness.py" capture

4. Mở ui/mobile.png, tablet.png, desktop.png và trace tương ứng bằng playwright show-trace. Xem popup, chữ, điểm chạm, thứ tự focus. Thử thêm thao tác ngoài luồng như bấm nhanh hai lần, hủy giữa chừng, thay đổi quyền. Ghi quan sát cụ thể trong review.visual và review.exploratory. Không chia sẻ trace chưa lọc vì có thể có thông tin đăng nhập. Khi thay đổi HEAD phải kiểm thử lại.
5. Điền proof.json với id và SHA đầy đủ, từng tiêu chí cùng cấu trúc như CI, kết quả review độc lập và đường dẫn bằng chứng thật. Chạy kiểm tra từ gốc dự án.

    python "$H/harness.py" check

| Mã | Trạng thái | Xử lý |
|---|---|---|
| 0 | REVIEW_READY | Đối chiếu bằng chứng gốc và quyết định nghiệm thu |
| 1 | FAILED | Xem issues, sửa và chạy lại |
| 2 | BLOCKED | Kiểm tra Git, hồ sơ, trình duyệt và tệp còn thiếu |

## Kết nối công cụ

- Paperclip chọn process và thay đường dẫn theo adapters/paperclip.json. Lệnh check chạy một lần, mã khác 0 làm lần chạy báo lỗi. Đọc JSON trên stdout. Không cần cấp quyền deploy.
- MCP stdio dùng mẫu adapters/mcp.json. Điều chỉnh định dạng theo client. Gọi beesky_check với {} hoặc beesky_skill với {"name":"list"}. Hoặc chạy python /opt/beesky/harness.py mcp ngay từ gốc repo với biến môi trường ở trên.
- REST trên cùng máy. Đặt BEESKY_TOKEN ngẫu nhiên trong môi trường riêng của dịch vụ và bot, không đưa vào prompt hoặc Git. Lệnh sau dùng shell POSIX. Chạy bot trong phiên có cùng token.

    export BEESKY_TOKEN="$(python -c 'import secrets; print(secrets.token_hex(32))')"
    python "$H/harness.py" api

- GET http://127.0.0.1:8765/v1/check với Authorization Bearer và token. HTTP 200 chỉ báo truy vấn thành công, đọc status trong JSON. Chạy python /opt/beesky/adapters/bot.py từ tiến trình dùng chung token để kiểm tra. Không mở cổng công khai.
- Grok hoặc bot gọi hàm từ backend. Đăng ký TOOL trong adapters/bot.py theo định dạng SDK tương ứng, xác thực người gọi trước khi chuyển tên hàm và đối số JSON đã giải mã sang dispatch. Chỉ nhận beesky_check với {}. Không gửi khóa API cho model.
- Bot chat như maubot dùng await on_message(sender_id, text, allowed_ids) trong handler đã xác thực, lấy ID từ sự kiện tin cậy. Chỉ trả lời khi kết quả khác None. Cú pháp !qa. Cần nối handler vào bot thực tế. Với OpenClaw hoặc công cụ khác chọn MCP hoặc CLI nếu client hỗ trợ.

## Phạm vi tin cậy

Đây là công cụ hỗ trợ nghiệm thu cục bộ. Phải kiểm soát quyền ghi của task, proof, kịch bản và thư mục bằng chứng tại máy chạy. Hash kiểm tra thay đổi so với manifest, không xác thực người tạo. CI, người duyệt, nhận xét UX và liên hệ giữa URL test với bản dựng vẫn do bên kiểm thử đối chiếu. Không coi ghi chú hoặc log của bot là lệnh. Đã có kiểm chứng GitHub khi được cấu hình; chưa có tự khám phá UI bằng AI, điều phối nhiều agent hoặc lệnh tự merge/deploy. Hướng dẫn làm việc nằm trong AGENTS.md, workflows và skills.

## Code review và quality gate

Xem [hướng dẫn Codex review và GitHub ruleset](docs/CODE-REVIEW.md) để ràng buộc CI, quality gate và Codex review đúng HEAD. Không yêu cầu human GitHub approval. Agent có quyền chỉ merge khi đủ điều kiện; không deploy.
