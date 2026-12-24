# Kiểm tra lưu trữ và khôi phục

## Dùng trong dự án

Nâng cấp bộ cài, chạy `beesky init --dry-run`, xem diff rồi chạy `beesky init`. Thêm `--claude` cho dự án dùng CLAUDE.md. Chạy `beesky doctor`. Khi ứng dụng có dữ liệu cần giữ, thêm `--persistent` vào lệnh start. Ví dụ cho nhánh thử với dữ liệu giả

    beesky start DB-1 --persistent --goal "Lưu khách hàng" --allow src/ --criterion "Đọc đúng bản ghi sau khi thay ứng dụng"
    beesky context

Sau khi hoàn tất thay đổi và có commit sạch, chạy

    beesky prepare
    beesky persistence
    beesky security
    beesky check

Lệnh prepare trả về thư mục state bên ngoài repo và tạo persistence.json cho cả task cũ. Đổi commit sẽ lưu bản đánh giá cũ và đặt lại duyệt. Báo cáo cũ sai HEAD bị từ chối. Mã 2 là BLOCKED. Lệnh persistence chỉ xét lưu trữ. Cả security và check đều kiểm tra lại cùng điều kiện. Muốn chặn phát hành, chủ dự án cần bắt buộc chạy check trên CI từ bản cài tin cậy, quản lý state và quyền phê duyệt ngoài phạm vi ghi của agent.

## Xử lý phát hiện

BeeSky đọc nội dung đã commit của các file thay đổi so với base. Bộ phân tích AST Python và các mẫu cho JS/TS, C#, Go cùng một số ngôn ngữ khác tìm thao tác ghi file, lưu trên trình duyệt và một số lệnh reset DB hoặc xóa volume. Đầu ra persistence gồm đường dẫn, dòng, loại và key. Không đưa nội dung code hoặc bản ghi khách hàng vào hồ sơ.

Không cho qua thao tác dùng file làm nguồn dữ liệu nghiệp vụ. Sửa code, commit và kiểm tra lại. Người duyệt độc lập có thể giải thích từng phát hiện hợp lệ trong decisions theo key đầy đủ, ví dụ

    {"<key>": {"purpose":"export","reason":"Xuất bản sao tải xuống từ DB, không đọc lại làm dữ liệu chính"}}

Các mục đích được hỗ trợ là export, fixture, configuration, log, cache và non_business. Lệnh hủy dữ liệu chỉ chấp nhận isolated_test với giải thích. Không tự tạo ngoại lệ. Bộ quét có thể bỏ sót wrapper, file không đổi, ngôn ngữ khác và lệnh tạo động. Phải review cả cấu hình volume, seed, migration và chính sách backup thực tế.

## Hồ sơ duyệt

Mặc định scope là database. Kiểm tra id, head, tên reviewer khác tác giả, reason, migration và approved trong persistence.json. Chỉ người duyệt được xác nhận approved sau khi đối chiếu. Chỉ dùng stateless nếu ứng dụng thực sự không có dữ liệu cần giữ và ghi rõ lý do. Task --persistent hoặc có migration không được dùng stateless.

Mỗi báo cáo được tạo bởi phép thử độc lập trong môi trường cô lập với dữ liệu giả, ở `state/persistence/<check>.json` (tối đa 1 MiB). Với mỗi tên check, điền SHA-256 chữ thường của đúng file vào `reports[check]`. Mỗi file có id, head, check, passed (boolean), source (mã lần chạy), observed (kết quả quan sát đã lọc) và các trường sau.

| check | Bằng chứng |
|---|---|
| db_commit | Đọc bằng kết nối DB khác sau khi thêm và sửa. snapshot là SHA-256 chữ thường của tập dữ liệu giả đã chuẩn hóa và sắp xếp ổn định. |
| recreate_readback | Thay ứng dụng, giữ DB, mở phiên mới và đọc lại. snapshot phải trùng db_commit. |
| write_failure | Ngắt DB test, save_rejected=true và file_fallback=false. |
| scheduled_backup | backup_id của bản sao, automatic=true, independent_storage=true, encrypted=true. Review lịch, thời gian lưu và người chịu trách nhiệm. |
| backup_alert | Thử sao lưu lỗi và quá hạn, failure_alert=true và stale_alert=true. |
| isolated_restore | Khôi phục vào DB tách biệt, isolated=true, cùng backup_id, cùng snapshot. restore_seconds và loss_seconds là số nguyên không âm, không vượt rto_seconds và rpo_seconds đã duyệt. Đối chiếu cả file đính kèm và metadata. |
| migration_retry, reconciliation | Khi migration=true, thêm cả hai báo cáo và mã băm. Thử chạy lại và đối soát bản ghi cũ, mới, trùng và xung đột. |

Các mã băm giúp đối chiếu nội dung. Chúng không xác thực danh tính người duyệt. BeeSky không tự truy cập production, tạo lịch backup hoặc chứng thực tính trung thực của báo cáo. Cấm dùng dữ liệu demo làm bằng chứng thật.
