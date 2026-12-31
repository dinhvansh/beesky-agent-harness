# Chọn cấu trúc thư mục và kiểm tra code

Chạy trong repo Git bằng bản BeeSky đã cài. Dùng được trước khi init và cả khi chưa có commit. Công cụ đọc cây Git của HEAD, bỏ qua thư mục build và thư viện phổ biến. Nếu dirty=true, những thay đổi chưa commit chưa được phân tích. Không tạo, chuyển hoặc xóa mã nguồn.

## Chọn chỗ đặt code

    beesky layout
    beesky layout --root frontend/src --feature customers --profile feature
    beesky layout --root frontend/src --profile feature --path features/customers/hooks/useSave.ts
    beesky layout --root backend/src --profile clean --feature customers

Nếu chỉ có một kiểu cấu trúc nhận diện được, BeeSky dùng kiểu đó để xem trước. SELECT_PROFILE nghĩa là cần chọn rõ mô hình. Khi có nhiều thư mục nguồn, chọn từng --root, dùng dấu chấm cho gốc repo. Đường dẫn --path tính từ thư mục nguồn. Lệnh xem trước trả mã 1 khi đường dẫn đề xuất vi phạm. Các lỗi tồn tại sẵn hiển thị trong issues và không làm hỏng lần xem trước. Không tự sửa lỗi bằng cách di chuyển hàng loạt.

Với dự án có sẵn, so sánh suggestions với tài liệu kiến trúc và module gần nhất. Ví dụ nếu các feature cũ dùng views và data thì BeeSky sẽ gợi ý hai thư mục đó. Quy tắc bắt buộc của từng mô hình vẫn giữ nguyên. Không bật mô hình nếu quy ước đang dùng không khớp.

| Mô hình | Quy tắc chính |
|---|---|
| feature | Tách features theo chức năng. Hook useX đặt trong hooks, tên *.api, *.service, *.schema theo thư mục api, services, schemas. Không import chéo feature hoặc từ shared lên feature. |
| fsd | Thứ tự app, pages, widgets, features, entities, shared. Cấm import ngược lên và giữa hai slice cùng tầng, trừ app và shared. |
| modular | Tách modules, không import chéo module trực tiếp. |
| clean | Domain không phụ thuộc tầng ngoài. Application không gọi presentation hoặc infrastructure trực tiếp. |
| hexagonal | Domain độc lập. Ports và application không import adapters. |
| layered | Thứ tự controllers, services, repositories, models. Không import ngược. |

Đây là quy ước gọn để lựa chọn, chưa bao phủ mọi biến thể kiến trúc. Dự án mới có thể bắt đầu bằng feature cho frontend, layered cho backend đơn giản. Chọn clean, modular hoặc hexagonal khi nghiệp vụ và ranh giới tích hợp cần tách riêng. Không áp đặt DDD hoặc microservice từ tên thư mục.

## Bật kiểm tra sau khi chủ dự án chọn

    beesky layout --root frontend/src --profile feature --limit 500 --adopt
    beesky layout --root backend/src --profile clean --adopt
    beesky context
    beesky architecture
    beesky check

Chỉ --adopt ghi layout.json ngoài Git theo đường dẫn policy_path trả về, dùng chung các task của clone trên máy đó. Chạy lại cùng quy tắc được phép. Cấm ghi đè quy tắc khác hoặc đặt hai gốc lồng nhau. Muốn đổi hoặc gỡ, chủ dự án sao lưu và sửa đúng mục trong policy_path hoặc xóa file khi không còn dùng. Nếu muốn kiểm tra trên CI, cung cấp bản quy tắc tin cậy qua BEESKY_LAYOUT trỏ đến file tuyệt đối trong môi trường sạch của CI. Ví dụ nội dung

    {"frontend/src":{"profile":"feature","limit":500},"backend/src":{"profile":"clean","limit":500}}

Dùng task và commit sạch để chạy architecture và check. Các lệnh này kết hợp layout với architecture.json hiện có. Chỉ chặn vi phạm tại file đã thay đổi trong gốc đã bật và vòng phụ thuộc đi qua file đó. File mã nguồn rời ở gốc bị chặn trừ một số entry point, cấu hình và test. Kiểm tra cả file khi sửa, kể cả lỗi cũ trong chính file đó. File quá ngưỡng dòng và file trùng nội dung từ 10 dòng trở lên chỉ cảnh báo. Chọn thư mục nguồn đúng phạm vi vì đường dẫn bên ngoài không được kiểm tra.

Phân tích phụ thuộc hỗ trợ Python bằng AST và mẫu import tương đối hoặc @/ cho JS, TS, JSX, TSX, MJS, CJS trong cùng thư mục nguồn. Alias khác, comment, import động, monorepo liên gốc và cơ chế phân giải của bundler cần review riêng. Các ngôn ngữ khác trong danh sách CODE chỉ có kiểm tra vị trí, kích thước và trùng lặp. File nguồn trên 4 MiB, symlink và lỗi phân tích cần xử lý trước khi đánh giá. Chỉ coi kết quả là một phần của review.
