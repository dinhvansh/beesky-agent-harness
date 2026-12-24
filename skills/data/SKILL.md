---
name: beesky-data
description: Chuyển nghiệp vụ đã xác nhận thành mô hình dữ liệu có thể đối chiếu với hệ thống đang dùng.
---
Lấy lược đồ thật từ migration và hợp đồng API. Mỗi thực thể cần chủ sở hữu, khóa định danh, thuộc tính bắt buộc, danh sách trạng thái, thời hạn lưu và nguồn chuẩn. Phân biệt mã nghiệp vụ với khóa kỹ thuật. Ghi lực lượng quan hệ hai chiều và trường hợp liên kết có thể trống.

Kiểm tra bản ghi trùng, tham chiếu mồ côi, cập nhật đồng thời và thay đổi lịch sử. Với trường mới, xác định dữ liệu cũ lấy giá trị từ đâu. Dùng dữ liệu giả để kiểm chứng. Không ghi vào cơ sở dữ liệu thực.

Bàn giao ERD cho người đọc nghiệp vụ hoặc DBML cho người triển khai. Đính kèm bảng chênh lệch với cấu trúc hiện tại, tác động tới báo cáo, kế hoạch chuyển đổi và hoàn tác. Không tạo migration khi chủ sở hữu dữ liệu chưa xác nhận.

## Lưu dữ liệu qua các lần triển khai

- Lưu khách hàng, bản nháp, giao dịch, cấu hình nghiệp vụ do người dùng chỉnh và lịch sử trong DB của dự án, tách khỏi thư mục triển khai và vòng đời container. Không dùng JSON trên đĩa, bộ nhớ, localStorage hay mock làm nguồn chuẩn. JSON cho API, cấu hình kỹ thuật, fixture và xuất dữ liệu vẫn hợp lệ.
- Nếu DB lỗi, báo lỗi ghi rõ ràng. Cấm báo lưu thành công, tự chuyển sang file, nạp lại dữ liệu mẫu, ghi đè hoặc xóa dữ liệu cũ khi khởi động.
- Với hệ thống đang dùng file, bảo toàn mọi phiên bản và các ghi nhận sau deploy. Đối chiếu theo khóa, phiên bản và thời điểm. Tách xung đột để người có trách nhiệm quyết định. Chỉ chuyển đổi theo kế hoạch đã duyệt có cách quay lui. Thử chạy migration hai lần để phát hiện mất hoặc trùng bản ghi.
- Trong môi trường cô lập dùng dữ liệu giả, tạo và sửa qua ứng dụng, đối chiếu bản ghi đã commit bằng kết nối độc lập. Thay container ứng dụng, giữ DB, đăng nhập phiên mới và kiểm tra lại. Ngắt kết nối DB thử nghiệm, xác nhận không có thông báo thành công giả hoặc file thay thế.

## Backup bắt buộc trước khi phát hành

- Mỗi ứng dụng có dữ liệu cần giữ phải có backup tự động. Xác minh dịch vụ sao lưu sẵn có hoặc cung cấp tác vụ sao lưu đã thử. Nêu chủ sở hữu, lịch, thời gian lưu, mức mất dữ liệu tối đa cho phép (RPO) và thời gian phục hồi mục tiêu (RTO). Chưa có mục tiêu thì ghi rõ cần xác nhận.
- Bao phủ DB, tệp đính kèm, metadata và cấu hình cần để phục hồi nhất quán. Bản sao được mã hóa, giới hạn quyền và lưu độc lập với máy chủ triển khai. Không đưa bản sao, khóa hay dữ liệu khách vào Git, log hoặc chat.
- Theo dõi kết quả và tuổi bản sao. Cảnh báo khi lỗi, quá hạn hoặc không chạy. Trước thay đổi rủi ro phải có điểm khôi phục phù hợp. Không tự bật lịch hoặc thao tác production.
- Thử phục hồi định kỳ vào môi trường tách biệt bằng dữ liệu giả. Đối chiếu số lượng, khóa, quan hệ, tệp và luồng đọc qua ứng dụng. Đo thời gian, đối chiếu RPO/RTO. Kiểm tra kịch bản backup thất bại và bản sao hỏng. Không ghi đè DB đang dùng.
- Ghi bằng chứng đã lọc gồm phiên bản, thời điểm sao lưu và phục hồi, kiểm tra toàn vẹn, kết quả và người xác minh. Thiếu backup tự động hoặc chưa chứng minh được phục hồi thì báo BLOCKED. Không coi việc có volume, replica hoặc file dump là đủ.

Dùng --persistent khi start cho ứng dụng có dữ liệu cần giữ. Sau commit chạy beesky prepare và beesky persistence. Đọc docs/PERSISTENCE.md để đối chiếu phát hiện, báo cáo và mã băm. Không tự duyệt hay chọn stateless để vượt kiểm tra.
