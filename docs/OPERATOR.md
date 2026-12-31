# Vận hành BeeSky 0.4

## Xem kết quả trong vài phút

Sau khi cài theo README, từ gốc Harness thực hiện các lệnh sau. Lệnh lab dùng Chromium trên trang giả, không cần LLM, tài khoản hay máy chủ. Mở state/lab/BeeSky-UI-QA.html sau khi chạy. CI lưu cùng báo cáo trong artifact beesky-ui-comparison.

    python harness.py skills
    python harness.py skills --name ui
    python tests/ui_lab.py state/lab
    python tests/pilot.py

Lab tìm các nút, ô nhập và menu đang hiện trên một trang HTML tự chứa. Công cụ tải lại trang giữa các phép thử, thử Tab, Escape, khoảng trắng, click hoặc tap, kiểm tra tràn khung, nhãn trạng thái mở và điểm chạm. Tối đa 12 thao tác mỗi kích thước, có giới hạn thời gian. Bộ thử cố tình thêm một quy tắc CSS vào bản tạm, yêu cầu phát hiện lỗi ở mobile rồi chạy lại bản gốc. Mã thoát 0 chỉ khi phát hiện đúng lỗi và kiểm tra lại đạt. Đây là heuristic, chưa có model tự suy luận về hình ảnh hoặc tự sửa mã sản phẩm.

Pilot dùng Git tạm, hồ sơ CI, người duyệt và bảo mật giả. Nó thử gửi khi thiếu phòng ban, nhập khoảng trắng, chọn phòng ban, gửi và đặt lại biểu mẫu. Trong cùng phiên trình duyệt, bấm gửi nhiều lần rồi tải lại chỉ tạo một đề nghị. Chọn Làm lại rồi gửi cùng nội dung tạo đề nghị thứ hai. Dữ liệu giả chỉ nằm trong sessionStorage của trang thử. Pilot kiểm tra thiếu trình duyệt phải trả BLOCKED. Bài thử còn xóa một ảnh để kiểm tra trạng thái BLOCKED. Không lưu dữ liệu vào ERP.

## Công việc trên repo khác

Dùng đường dẫn tuyệt đối H trỏ tới bản cài Harness được duyệt. Chuyển thư mục làm việc sang repo đích, đặt BEESKY_STATE riêng cho từng PR và BEESKY_BASE theo README. Giữ quyền ghi hồ sơ và cấu hình tách khỏi người sửa code. Dùng git status để kiểm tra trước khi chạy.

| Lệnh sau python "$H/harness.py" | Mục đích |
|---|---|
| context | Đọc task.json, HEAD, phiên trước và tối đa 3.000 ký tự mỗi tệp project.md, decisions.md, handoff.md trong state. Không gửi nội dung lên mạng. |
| skills --name tdd | Đọc hướng dẫn tương ứng. Qua MCP gọi beesky_skill với name là list hoặc tên skill. Bot REST chỉ đọc trạng thái. |
| architecture | Đọc architecture.json trong state. Kiểm tra import trên file đã đổi, dùng AST Python và đối chiếu văn bản JS/TS. |
| capture | Chạy kịch bản được người kiểm thử duyệt trên ba viewport. |
| explore | Nếu task có fixture trỏ tới HTML được Git theo dõi, tạo thêm ảnh và exploration.json gắn HEAD, id và hash. |
| import-reports | Đọc báo cáo đã có, đặt lại phê duyệt bảo mật, chỉ ghi số lượng và mã phát hiện nội bộ. |
| security | Chỉ kiểm tra hồ sơ bảo mật, không thay cho check. |
| check | Kiểm tra tổng hợp, gồm các điều kiện bổ sung đã cấu hình. |
| checkpoint | Lưu session.json sau mỗi lượt sửa. Hai lần cùng trạng thái lỗi và nguyên nhân thì stop=true. Cùng HEAD sẽ giữ trạng thái dừng. |

Dùng task mẫu đã điền đủ. Nếu cần kiểm tra kiến trúc hoặc GitHub, đặt architecture hoặc github thành true trong task và chép tệp tương ứng từ templates vào state. Không chép hàng loạt config. Khi có file cấu hình, check luôn áp dụng. Để thử khám phá, đặt ui=true và fixture="examples/request.html" nếu file này tồn tại trong repo đích. Thiếu ảnh, sai SHA hoặc thiếu trình duyệt sẽ chặn. Chỉ chạy trên dữ liệu giả và môi trường cô lập. Trang thử bị giới hạn request nhưng đây không phải sandbox cho HTML lạ. capture chạy Python với quyền của tài khoản hiện tại.

Khi checkpoint dừng, bàn giao cho người khác. Sau khi có thay đổi, kiểm tra lại trên commit mới. Không có lịch nền. Người vận hành có thể lưu trữ phiên cũ và tạo state mới khi quyết định đổi hướng.

## Kiểm chứng GitHub

Trong github.json đặt repository, pr, base, workflow do chủ dự án cấu hình. Có thể cấp BEESKY_GITHUB_TOKEN chỉ đọc cho tiến trình check nếu cần. Xác minh PR mở cùng repo, HEAD, nhánh đích, workflow đúng đường dẫn, kết quả run mới nhất, Codex review hoàn tất sạch trên HEAD, không cần human approval và không có yêu cầu sửa còn hiệu lực. Nếu dữ liệu không đủ hoặc vượt giới hạn truy vấn một trang, trả BLOCKED. Mặc định không gọi GitHub. Danh sách tin cậy, tệp workflow và dữ liệu được cung cấp phải do người có thẩm quyền bảo vệ. Không tự khai review; chỉ merge nếu đủ CI, Codex review và quality gates; không deploy.

## Báo cáo ngoài cho chế độ ngoại tuyến

Trong BEESKY_STATE/incoming chuẩn bị bandit.json, pip-audit.json và gitleaks.json xuất từ CI tin cậy, cùng source.json theo templates/source.json. Tên công cụ là khóa. Dùng SHA-256 của byte gốc từng tệp, đánh dấu completed chỉ khi công cụ chạy đủ phạm vi. Điền id và head tương ứng trong security/audit.json trước khi import. Bảo vệ tệp gốc vì có thể có dữ liệu nhạy cảm.

Bandit phải có metrics, results và errors rỗng. pip-audit cần dependencies có vulns cho từng mục. Gitleaks cần danh sách JSON. Vì hai định dạng sau không luôn có mức độ, mặc định đưa phát hiện dependency vào High và secret vào Critical để người phụ trách phân loại. Một lần nhập mới vô hiệu hóa phê duyệt trước khi đọc báo cáo. Nếu nhập gián đoạn, cần nhập lại đầy đủ. Chạy lại đánh giá sau import và hoàn tất bốn mục thủ công. Đây là chế độ ngoại tuyến khi không có chính sách GitHub. Không coi hồ sơ do chính tác giả thay đổi là phê duyệt.

## Giới hạn

JS/TS không phân giải alias, import động phức tạp hoặc comment. Review thủ công vẫn cần thiết. Dữ liệu demo, cấu hình mẫu, ảnh, báo cáo và kết quả kiểm thử trên repo này không chứng minh trạng thái của E-Office hay bot bên ngoài.

## Kiểm tra Paperclip và bot cục bộ

Chạy `python tests/paperclip_lab.py` trong môi trường kiểm thử cô lập, có Node, Git, Gitleaks, gói Python của BeeSky và cổng loopback 8765 trống. Đặt PAPERCLIP_ROOT tới checkout Paperclip tin cậy đã cài phụ thuộc và TSX_CLI tới tệp cli.mjs của tsx. Không dùng token hoặc dữ liệu thật. Bài thử nạp trực tiếp process adapter của Paperclip, gọi lệnh check cố định trong repo tạm và so sánh trạng thái cùng số lỗi với handler bot qua REST. Không khởi động lịch hay gửi tin ra dịch vụ bên ngoài.

Đã kiểm thử với Paperclip 19998d672ad2417b199adf75c593ee326457057e. Ba cặp trạng thái và mã thoát là REVIEW_READY (0), FAILED (1), BLOCKED (2). Người gửi không được phép và lệnh khác !qa không nhận kết quả. Kiểm thử này không xác minh danh tính trên nền tảng nhắn tin bên ngoài.

## Báo cáo CI đã xác minh cho dự án dùng GitHub

Với task có github=true hoặc có github.json, BeeSky bắt buộc xác minh nguồn ba báo cáo tự động. Không dùng incoming để thay khi GitHub lỗi. Dự án cũ cần cập nhật cấu hình trước lần nhập tiếp theo. Chế độ ngoại tuyến cho dự án không dùng GitHub vẫn dựa trên dữ liệu do người phụ trách cung cấp.

1. Người vận hành bảo vệ main, mã kiểm tra và thư mục state ngoài quyền ghi của nhánh PR. Dùng workflow .github/workflows/reports.yml cùng bộ thu collect_ci.py và các mô-đun BeeSky trên main đã duyệt. Chạy thủ công BeeSky protected reports từ main với head là SHA 40 ký tự của nhánh cần kiểm tra trong cùng repo. Không chạy trình cài đặt hoặc kịch bản của nhánh đó.
2. Workflow dùng quyền đọc nội dung. Bandit quét mã Python, pip-audit kiểm tra các gói trực tiếp ghim phiên bản trong requirements.txt, Gitleaks quét Git. Chỉ dùng cho danh sách gói công khai được phép truy vấn. Không bao gồm dependency bắc cầu chưa ghim. Lỗi công cụ hoặc định dạng không hỗ trợ làm dừng thu thập. Chỉ tải lên summary.json chứa repo, SHA, run và mức độ phát hiện. Không xuất log thô. Khi cần điều tra, chạy lại scanner trong môi trường tin cậy.
3. Trong github.json, đặt controller_sha là SHA của main đã duyệt và report_run là ID số của lần chạy trên. Giữ workflow là đường dẫn CI của PR. Cấp BEESKY_GITHUB_TOKEN có quyền đọc Actions, PR, bình luận và nội dung cần xác minh, chỉ ở tiến trình vận hành, không cấp cho bot. Chạy beesky prepare rồi beesky import-reports. Lệnh nhập đặt lại duyệt và trả mã 1 khi có phát hiện.
4. Soát riêng bốn mục access, privacy, infrastructure và agent. Chạy beesky security và beesky check. Dữ liệu bị chặn nếu sai repo, SHA, phiên bản controller, lần chạy, digest, quá hạn 7 ngày hoặc không đọc được nguồn. Khi main thay đổi, rà soát lại và tạo run mới. Codex review phải trên đúng HEAD; không yêu cầu human GitHub approval. Quyền sở hữu state và bảo vệ main do chủ repo quản lý.
5. Chỉ áp dụng quy trình này cho repo có bộ thu tin cậy. Để hoàn tác, khôi phục phiên bản BeeSky và cấu hình trước đó, sau đó đánh giá lại bằng chứng. Không tự duyệt hoặc dùng dữ liệu mẫu để nghiệm thu.
