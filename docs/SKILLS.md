# BeeSky 0.6 · Chọn skill theo công việc

## Dùng ngay

Mở repo đã chạy beesky init, trên nhánh tính năng của anh. Mỗi task có một mã riêng.

    beesky skills
    beesky start REQ-06 --goal "Duyệt phiếu mượn thiết bị qua API" --allow src/ --criterion "Người lập không tự duyệt" --criterion "Bấm lại không tạo lượt duyệt trùng" --require-plan
    beesky context
    beesky plan

Trong phiên agent, có thể giao việc như sau.

> Chạy beesky context. Đọc phần làm rõ nghiệp vụ và quyền trước. Dùng beesky plan, điền quy tắc có nguồn và ca thành công, ngoại lệ cho từng tiêu chí. Hỏi tôi những điểm chưa rõ có thể đổi kết quả nghiệp vụ. Chỉ đọc hướng dẫn sơ đồ phù hợp. Không coi kế hoạch là kết quả kiểm thử.

## 14 hướng dẫn có sẵn

| Dùng khi | Tên |
|---|---|
| Tiếp quản công việc, nạp quyết định | context |
| Xác định nguồn quy tắc, giả định, điểm cần hỏi | business |
| Thiết kế chuyển trạng thái và bàn giao | process |
| Xác định thực thể, khóa, tác động dữ liệu | data |
| Ma trận quyền, kiêm nhiệm, sở hữu | access |
| Rà soát thiết kế trước khi viết UI | ux |
| Thiết kế trường hợp kiểm thử | scenarios |
| Ranh giới module | architecture |
| Ca đỏ, sửa, kiểm tra lại | tdd |
| Tìm nguyên nhân | debug |
| Chạy trình duyệt và kiểm tra ảnh | ui |
| Rà soát bằng chứng bảo mật | security |
| Phản biện thay đổi | review |
| Đối chiếu trước khi bàn giao | verify |

Chạy beesky skills --name business để xem chi tiết. Lệnh context gợi ý thứ tự theo mục tiêu, tiêu chí, cờ UI và lỗi trước. Danh sách chỉ là tên. Chọn một hướng dẫn mỗi lần. Ví dụ không tự áp dụng Ant Design cho ứng dụng dùng thư viện khác.

## Nhập gói riêng

    beesky pack "/path/to/your-skills.zip"
    beesky skills
    beesky context
    beesky skills --name local-erd
    beesky skills --name local-ant-design-enterprise-ui-ux --ref references/UI_UX_DESIGN_RULES.md

ZIP cần có từng thư mục tên-skill/SKILL.md ở cấp đầu, frontmatter có name trùng thư mục và description. Chỉ nhận tên chữ thường ASCII, số và gạch ngang. Giới hạn 4 MiB, tối đa 512 mục và 512 KiB mỗi mục. Đặt ZIP nguồn ngoài repo. Bản lưu theo clone nằm trong BEESKY_HOME, mặc định dưới ~/.beesky. Đây là dữ liệu riêng của máy, không tự đồng bộ giữa các máy. Tệp SHA-256 phát hiện thay đổi ngoài ý muốn, không chứng thực nhà phát hành. Chỉ nhập gói tin cậy. Lệnh --replace thay gói hiện có sau khi kiểm tra.

Lệnh pack không giải nén hoặc chạy code. Chỉ đọc SKILL.md và tham khảo văn bản cho phép ở references. Tệp renderer, hình và mã đi kèm được giữ nguyên trong ZIP. Cài renderer, môi trường Java, D2 hoặc Node nếu anh chủ động chọn sử dụng chúng. Không gọi công cụ kết xuất online với thông tin riêng. Một số hướng dẫn gốc dùng lệnh đặc thù của agent khác. Điều chỉnh theo quyền và công cụ đang có.

Chỉ client MCP chạy qua beesky mcp có beesky_route và bộ riêng. beesky_route trả danh sách tên. beesky_skill lấy nội dung theo name và ref tùy chọn. Khi agent gọi đọc nội dung, dữ liệu có thể được gửi tới mô hình của client đó. Không chia sẻ MCP với client không tin cậy. Bộ riêng không được đưa vào repo, workflow hoặc API bot. Để gỡ gói, xóa riêng private.zip và private.sha256 trong thư mục clone tương ứng bên ngoài Git.

## Từ kế hoạch tới kiểm thử

1. Dùng --require-plan khi start để biến hồ sơ phân tích thành điều kiện bàn giao. Task cũ không bị bắt buộc thay đổi.
2. beesky plan khởi tạo plan.json ngoài repo và sinh bản đọc plan.md. Chỉ sửa JSON. Chạy lại để cập nhật Markdown. Mỗi tiêu chí có đúng hai dòng cơ sở. Thử thêm ca trong test thật khi cần.
3. Ghi điều đã xác nhận và nguồn vào confirmed. Ghi giả định vào assumptions. Giữ câu hỏi ảnh hưởng tới nghiệp vụ ở questions tới khi có quyết định. Hoàn thiện actor, given, when, then cho từng dòng. Không xóa câu hỏi để lách điều kiện.
4. DRAFT còn thiếu thông tin. SPEC_READY chỉ cho biết cấu trúc và độ phủ cơ bản đã đủ. Nếu task yêu cầu plan, thiếu tệp sẽ BLOCKED, thiếu trường hoặc còn câu hỏi sẽ ngăn REVIEW_READY. Không tự xác minh sự đúng đắn của câu trả lời hay nội dung nguồn.
5. Chạy test thật theo docs/OPERATOR.md. Chỉ ra khác biệt giữa kịch bản đã thiết kế và kịch bản thực sự đã chạy. Chuẩn bị bằng chứng đúng HEAD. Không đưa dữ liệu riêng lên GitHub public.

## Rà soát độ phức tạp

Chạy `beesky check` trên commit sạch với hồ sơ task. Đọc `simplicity.warnings` trước khi duyệt. Cảnh báo không tự kết luận code sai. Nếu có cảnh báo hoặc file bị bỏ qua, hồ sơ review phải có kết luận cho từng mục; thiếu hồ sơ thì BLOCKED, xác nhận cần sửa thì FAILED. Nếu thiếu kết quả, kiểm tra lỗi hồ sơ hoặc Git trước.

| Rule | Dấu hiệu cần xem |
|---|---|
| branches | Ít nhất 10 từ khóa rẽ nhánh, vòng lặp hoặc toán tử logic trong một đoạn thêm liên tiếp (đặt lại khi gặp định nghĩa hàm hoặc lớp Python) |
| length | Hơn 50 dòng trong đoạn thêm sau khi lọc dòng trống và một số dòng chú thích |
| duplicate | 6 dòng trùng liên tiếp giữa hai vị trí mới, bỏ khoảng trắng hai đầu và một số dòng chỉ đóng mở khối |
| large_change | Hơn 400 dòng thêm trong các file nguồn đã phân tích |

Đối chiếu path và line với commit đang xét. Với duplicate, original chỉ nơi xuất hiện trước. Mỗi file báo tối đa một lần cho mỗi loại. Bộ kiểm tra dùng diff từ merge-base, chỉ tính phần thêm của Python, JS/JSX/MJS, TS/TSX và Go. Đây là ước lượng theo văn bản. Chuỗi và bình luận có thể gây báo nhầm, nhiều hàm có thể nằm trong cùng đoạn. Không suy ra điểm cyclomatic hay cognitive theo hàm. Tìm trùng với code cũ khi review thủ công.

Trạng thái complete áp dụng cho các đuôi hỗ trợ. partial liệt kê skipped khi vượt 40 file nguồn, file lớn hơn 256.000 byte, liên kết hoặc dữ liệu nhị phân. unavailable báo lỗi đọc Git. Với partial, duyệt thủ công từng file bị bỏ qua. Với unavailable, phải sửa lỗi phân tích và chạy lại; không dùng ngoại lệ để bỏ qua. Không đưa mã nguồn vào kết quả.

### Quality gate cho simplicity

Chạy `beesky check`. Nếu `simplicity_gate.items` không rỗng, agent review độc lập ghi vào `proof.json` ở ngoài repo, dưới `review.simplicity`:

```json
{
  "report_digest": "<simplicity_gate.report_digest>",
  "decisions": [
    {
      "decision": "accepted",
      "reason": "Lý do cần thiết cho yêu cầu hiện tại hoặc kết quả kiểm tra thủ công",
      "evidence": "Đường dẫn test, vị trí diff hoặc bằng chứng cụ thể"
    }
  ]
}
```

Mỗi quyết định theo đúng thứ tự của `simplicity_gate.items`, gồm cả mục skipped. Dùng `changes_required` nếu phát hiện vấn đề thực tế; sửa và chạy lại trên HEAD mới. Không chấp nhận một mục chỉ vì ít dòng, cũng không yêu cầu refactor chỉ vì nhiều dòng. Không tự điền thay người duyệt. Report digest ràng buộc base, HEAD, task và kết quả; thay đổi bất kỳ thành phần nào yêu cầu duyệt lại. Với báo cáo sạch, vẫn cần review độc lập thông thường. Khi bật kiểm chứng GitHub, phải có Codex review thật trên HEAD hiện tại. Receipt chỉ ràng buộc nội dung hồ sơ cục bộ; không cần GitHub human approval hoặc marker trong approval. Codex review không chứng thực nội dung proof.json ngoài repo; đối chiếu quyết định với diff và bằng chứng, đưa nội dung không nhạy cảm vào PR trước khi yêu cầu review. File hồ sơ phải nằm ngoài quyền ghi của tác giả. Không sửa hồ sơ đã duyệt để lách gate.

Tính năng này chặn REVIEW_READY của BeeSky, không tự thiết lập ruleset hoặc chặn nút Merge GitHub. Các tín hiệu tự động hiện chỉ là cảnh báo heuristic; người duyệt vẫn phải kiểm tra dependency, abstraction, code chết và tái sử dụng kể cả báo cáo sạch.
