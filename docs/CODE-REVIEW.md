# Code review và quality gate

## Quy tắc merge

**CI PASS + Quality Gate PASS + Codex Review PASS → Merge.** Không yêu cầu human GitHub approval hoặc deploy. Người/agent được chủ dự án cấp quyền merge kiểm tra đúng PR và HEAD trước khi gọi merge; BeeSky CLI/MCP/REST vẫn chỉ đọc kết quả và không tự gọi GitHub merge API.

| Điều kiện | Cách xác minh |
|---|---|
| CI | Workflow cấu hình thành công trên HEAD mới nhất, base đã cập nhật |
| Security, architecture, persistence, UI | Giữ nguyên tất cả bằng chứng và điều kiện hiện có |
| Simplicity | Mỗi warning/skipped có quyết định và bằng chứng đúng report digest; không tự bỏ qua |
| Codex | Bot chính thức đã hoàn tất review HEAD hiện tại, không còn findings |
| Review threads | Không có yêu cầu sửa còn hiệu lực hoặc thread chưa giải quyết |

Codex Code Review sử dụng mục Codex Code Review Guidelines của AGENTS.md. Sửa finding thật, chạy lại test và yêu cầu `@codex review` sau khi đổi HEAD. Không tự đánh dấu resolved hoặc khai PASS để lách gate. Đọc toàn bộ diff và báo cáo simplicity; không chặn chỉ vì số dòng. Không khai giả approval.

## Kiểm chứng trong BeeSky

Với repo bật `github=true` trong task hoặc có github.json ngoài repo, check truy vấn GitHub REST từ state tin cậy: PR mở, không nháp, cùng repo và base/HEAD đúng, CI mới nhất, bình luận tóm tắt của bot Codex thực sự (login và ID bot), SHA đầy đủ, trạng thái hoàn tất và cả hai cờ findings đều false. Bình luận giả, reaction, review đang chạy, kết quả cũ, schema lạ, thiếu dữ liệu hoặc phân trang vượt giới hạn đều không đạt. Yêu cầu sửa GitHub vẫn chặn. Định dạng summary v1 này được quan sát trên PR thật, không phải API Codex công khai có hợp đồng ổn định; nếu thay đổi, gate phải giữ trạng thái không đạt cho đến khi cập nhật xác minh. Không hạ kiểm tra để merge.

Giữ bằng chứng simplicity trong proof.json ngoài repo; không cần receipt trong một human approval. Bot không ký proof ngoài repo. Reviewer/agent đối chiếu hồ sơ với diff và đưa kết luận không nhạy cảm vào PR trước khi review lại. Offline không có xác thực GitHub; vẫn cần hồ sơ review AI độc lập, không dùng tự khai PASS thay kết quả thật. Các phê duyệt nghiệp vụ, bảo mật, persistence và UAT vẫn giữ nguyên, không phải là human GitHub approval.

## GitHub settings (chủ repo)

1. Bật Automatic Code Review tại https://chatgpt.com/codex/cloud/settings/code-review và xác nhận bot trên PR.
2. Ruleset cho main: require PR, required approvals = 0 (không yêu cầu approval của người), require conversation resolution, require status checks `verify` từ GitHub Actions và branch up-to-date, bảo vệ force push/xóa nhánh.
3. Không chọn tên status check Codex chưa thực sự tồn tại. BeeSky check xác minh Codex nhưng không tự đăng required status check; ruleset riêng không chặn nút Merge khi chỉ thiếu Codex review. Người/agent được phép merge phải kiểm tra kết quả thật và thread chưa xử lý trên GitHub trước khi merge. Không thêm deploy, PAT hoặc API key cho Codex. Nếu repo đã có ruleset yêu cầu approval, chủ repo chỉnh chính sách tương ứng; việc commit tài liệu không sửa cấu hình GitHub.

## Nghiệm thu

- CI xanh, Codex chưa xong/sai SHA/có finding → không merge.
- CI đỏ, Codex xanh → không merge.
- Cả hai xanh nhưng thiếu bằng chứng quality gate hoặc thread còn mở → không merge.
- Tất cả đạt, không có human approval → cho phép merge; không deploy.
