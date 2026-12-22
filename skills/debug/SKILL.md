---
name: beesky-debug
description: Tìm nguyên nhân ca đỏ, kết quả chập chờn hoặc hồi quy.
---
Đọc context, chữ ký lỗi gần nhất và SHA. Không sửa khi chưa có đường tái hiện.
1. Giữ cùng dữ liệu giả, vai trò, viewport và nhánh. Ghi bước đầu tiên sai kỳ vọng. Đối chiếu DOM với ảnh trước khi kết luận API lỗi.
2. So với ca đang đạt. Nêu một giả thuyết có thể bác bỏ và đo một biến. Với tràn ngang, so sánh cạnh phải với document.documentElement.clientWidth.
3. Khóa lỗi bằng test hồi quy, sửa ở nguồn, chạy lại test và các ca lân cận. Lưu chứng cứ đã lọc.
4. Chạy checkpoint sau mỗi lần sửa. Nếu hai lần không tiến triển hoặc hết ngân sách, dừng, ghi giả thuyết bị loại, dữ kiện còn thiếu và cách tiếp tục.
