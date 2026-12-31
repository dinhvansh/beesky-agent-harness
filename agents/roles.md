# Phân vai

| Vai trò | Đầu vào | Kết quả bàn giao |
|---|---|---|
| Lập kế hoạch | Yêu cầu chủ sản phẩm | Mã việc, phạm vi file, tiêu chí có thể quan sát |
| Lập trình | Phạm vi đã thống nhất | Diff nhỏ, kiểm thử hồi quy, SHA |
| Kiểm thử | Bản dựng đúng SHA | Từng bước tái hiện, kết quả mong đợi và thực tế, log hoặc ảnh đã lọc |
| Review | Diff và bằng chứng | Kiểm tra lại ca rủi ro, nhận xét theo mức độ, kết luận gắn SHA |

Chủ sản phẩm có thể kiêm lập kế hoạch. Tách vai trò review AI khỏi agent viết code. Codex review độc lập trên GitHub không cần human approval; kiểm soát bảo mật/UAT giữ riêng.
