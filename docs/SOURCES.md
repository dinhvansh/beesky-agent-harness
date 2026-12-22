# Nguồn và phạm vi sử dụng

Các hướng dẫn BeeSky được viết lại bằng tiếng Việt, rút gọn theo quy trình repo và có lệnh kiểm chứng. Không nạp script hoặc prompt ngoài mạng lúc chạy. Giữ giấy phép của hai dự án tham khảo và chuyển thể.

- [WalkingLabs · harness-creator](https://github.com/walkinglabs/learn-harness-engineering/tree/fe2c4ebd2010aa877b504e141437729296c934e8/skills/harness-creator) → context, bàn giao và phân quyền. [MIT](../licenses/walkinglabs.txt)
- [Superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills) → test-driven-development, systematic-debugging, receiving-code-review, verification-before-completion. [MIT](../licenses/superpowers.txt)
- Browser exploration, kiểm tra kiến trúc, bộ chuyển đổi và kiểm tra bằng chứng được viết riêng cho BeeSky.

Khi cập nhật nguồn, so sánh theo commit, kiểm tra thay đổi quyền và giấy phép, chạy lại ca âm trước khi chấp nhận. Không trao quyền thực thi cho tài liệu do PR cung cấp.

Để đọc bản gốc, chạy python skills/fetch_sources.py /đường/dẫn/tham-khảo ngoài repo. Lệnh tải 5 skill và 4 tài liệu bổ trợ từ hai nguồn trên, so khớp SHA-256 với skills/sources.lock.json, không tự đăng ký hoặc chạy chúng. Giữ kèm giấy phép khi phân phối lại. Hướng dẫn tiếng Việt hoạt động offline mà không cần tải.
