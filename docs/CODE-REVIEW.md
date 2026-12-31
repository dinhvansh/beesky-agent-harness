# Code review và quality gate

## Tận dụng hệ thống đang có

- Codex Code Review sử dụng mục `Codex Code Review Guidelines` tại gốc `AGENTS.md`. Quy tắc riêng của repo ứng dụng nằm trong AGENTS.md tương ứng; không lấy quy tắc repo khác làm chuẩn.
- `BeeSky CI / verify` trên PR chạy quét Gitleaks lịch sử, kiểm thử đơn vị, security demo, onboarding, tích hợp browser/CLI/REST/bot/MCP, kiểm tra Python boundaries và ca UI/pilot giả lập. Tên check thực tế trên GitHub là `verify` (app GitHub Actions).
- Simplicity trong job verify là cảnh báo; beesky check yêu cầu quyết định theo từng mục cảnh báo và skipped, có bằng chứng đúng báo cáo. Thiếu thì BLOCKED, xác nhận cần sửa thì FAILED. Xem [SKILLS.md](SKILLS.md) để biết ngưỡng và giới hạn. Không biến heuristic số dòng thành cổng chặn vì kết quả có thể dương tính giả.
- Ở repo ứng dụng đã cài BeeSky, dùng cấu hình github=true và templates/github.json do chủ dự án giữ ở state tin cậy, xem [OPERATOR.md](OPERATOR.md). Kiểm tra từ checkout sạch, đúng HEAD. Không khai khống approval hoặc dùng hồ sơ lab làm chứng cứ thật.

## Quyết định merge

| Điều kiện | Cách xác minh | Khi thiếu hoặc sai |
|---|---|---|
| CI | Check verify thành công trên PR hiện tại, base đã cập nhật | Chặn |
| Security và architecture | CI hiện có, policy đúng repo, người duyệt xem diff và rủi ro chưa được test | Chặn nếu vi phạm hoặc chưa đủ bằng chứng |
| Simplicity | Đối chiếu diff, ghi quyết định và bằng chứng từng mục theo [SKILLS.md](SKILLS.md). Khi dùng GitHub, approval phải có receipt đúng hồ sơ | Chặn nếu thiếu kết luận hoặc có vấn đề xác nhận; không chặn chỉ vì ngưỡng |
| Codex | Xem kết quả review của connector cho đúng HEAD; sau khi sửa yêu cầu lại bằng @codex review | Chờ nếu chưa có bằng chứng review |
| Review độc lập | Reviewer có quyền ghi, khác tác giả, review đúng diff mới nhất, không còn blocking finding hoặc thread chưa xử lý | Chặn |
| Merge | Chủ dự án/người được phép chọn merge sau khi đủ các điều kiện | Không deploy; không tự cấp quyền bỏ qua |

Codex có thể gửi review COMMENTED khi phát hiện vấn đề hoặc phản ứng 👍 khi không có đề xuất. Đây không phải APPROVED hay một required status check có giao diện cam kết công khai. Reaction trên PR có thể không chỉ rõ commit; không dùng reaction cũ hoặc receipt text do tác giả tự khai để biến thành PASS tự động. Nếu không xác định được lượt review của HEAD mới nhất, yêu cầu lại và nhờ reviewer độc lập xác nhận. Người duyệt ghi SHA, review/link (nếu có), xử lý cảnh báo và kết luận trong review. P0/P1/P2 có tác động cần xử lý trước merge; P3 không chặn trừ khi vi phạm thực tế yêu cầu. Không tự đánh dấu resolved để lách gate. Sau bất kỳ thay đổi head/base ảnh hưởng diff phải đối chiếu lại.

## Bật enforcement trên GitHub (chủ repo)

1. Bật Automatic Code Review cho repo tại https://chatgpt.com/codex/cloud/settings/code-review và xác nhận bot thật trên PR.
2. Sau khi quan sát check `verify` có mặt trên PR, vào Settings → Rules → Rulesets → New branch ruleset. Chọn Active và chỉ target `main` (hoặc default branch thích hợp), không thêm bypass actor thông thường.
3. Require a pull request before merging; tối thiểu 1 approving review; dismiss stale approvals; require approval of the most recent reviewable push; require conversation resolution. Không tự approve hoặc dùng tài khoản giả. Repo một người cần reviewer độc lập có quyền ghi; nếu chưa có thì gate giữ BLOCKED.
4. Require status checks to pass; chọn `verify` đúng nguồn GitHub Actions, bật require branches to be up to date before merging. Không chọn tên tự suy đoán là Codex. Với repo khác chọn chính xác tên CI thực tế.
5. Giữ chặn force push và xóa nhánh; không thêm workflow deploy, PAT hay API key cho Codex. Không bật auto-merge trong BeeSky.

Các bước này là cấu hình ngoài Git, không có hiệu lực chỉ vì tài liệu được commit. Ruleset chặn CI/approval/thread ở GitHub; việc xác minh Codex đúng HEAD và chất lượng nhận xét vẫn do reviewer độc lập thực hiện trước approval. Không tạo bot parse emoji/comment hoặc dựa vào marker không có hợp đồng ổn định. Không hạ số approval để tiện merge.

## Nghiệm thu cổng trên PR thử nghiệm

- PR CI fail, không có approval → GitHub chặn merge.
- CI pass nhưng chưa duyệt → chặn merge.
- Có approval rồi push commit mới → approval cũ không hợp lệ; CI và review mới cần chạy.
- Có thread chưa giải quyết → chặn merge.
- CI pass, đúng HEAD, Codex review đã được đối chiếu và reviewer độc lập đã xác nhận/làm rõ findings → cho phép người có quyền merge; không kích hoạt deployment.

Không cố ý đưa secret thật hoặc mã gây hại lên repo để thử. Dùng repo/fixture tạm cho case âm. Khi cấu hình nhầm, sửa đúng ruleset/check với chủ repo; không bỏ qua approval trong một PR đang lỗi.

## Áp dụng cho các dự án dùng BeeSky

Tại mỗi repo đích, thêm mục review ngắn tương ứng vào AGENTS.md, giữ nguyên quy tắc nghiệp vụ/kiến trúc riêng. Bật Codex và ruleset trên chính repo đó. Đọc simplicity và policy qua beesky check như hiện tại. Không tự thay AGENTS.md đã cài hoặc bật ruleset hàng loạt.
