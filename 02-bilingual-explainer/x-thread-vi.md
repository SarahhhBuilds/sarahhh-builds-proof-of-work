# X Thread — Bản nháp tiếng Việt

> **Bài mẫu dạng nháp của Sarahhh Builds. Chưa đăng. Không phải sản phẩm cho khách hàng hay lời khuyên tài chính.**

## 1/9
Một ví Solana có thể trông giàu hơn hoặc đáng tin hơn thực tế.

Tên token bị sao chép, khoản dust nhỏ và nhãn thân thiện trên explorer đều có thể đánh lừa bạn.

Đây là cách mình đọc hoạt động onchain 🧵

## 2/9
Bắt đầu từ điều cơ bản: đúng toàn bộ địa chỉ, đúng cluster.

Xem lịch sử công khai chỉ cần địa chỉ ví hoặc chữ ký giao dịch—không bao giờ cần seed phrase hay private key.

## 3/9
Hãy so sánh toàn bộ địa chỉ, không chỉ vài ký tự đầu và cuối.

Address poisoning đưa địa chỉ gần giống vào lịch sử, chờ bạn sao chép nhầm người nhận.

## 4/9
Token không nằm “bên trong” địa chỉ ví.

Mỗi số dư token nằm ở một token account riêng, gắn với một mint và một owner. Địa chỉ ví chủ yếu hiển thị SOL.

## 5/9
Danh tính của token là mint address—không phải tên, ticker hay logo.

Một mint khác có thể sao chép phần trình bày. Hãy lấy mint từ nguồn chính thức và so từng ký tự.

## 6/9
Đọc giao dịch theo từng lớp:

Trạng thái → người ký → instruction → biến động số dư → log.

Nhãn explorer là diễn giải. Biến động số dư mới cho thấy tài sản nào thật sự di chuyển.

## 7/9
SOL giảm một khoản nhỏ không phải lúc nào cũng là mua token hay mất tiền.

Đó có thể là base fee, prioritization fee tùy chọn, hoặc số dư hoàn lại cho token account mới.

## 8/9
Khi explorer hiển thị điều gì bất thường, hãy đối chiếu.

Một explorer khác hoặc RPC như getTransaction có thể cho thấy dữ liệu gốc, không qua lớp nhãn thân thiện.

## 9/9
Nguyên tắc của mình: mô hình tài khoản trước, biến động số dư sau, nhãn diễn giải cuối cùng.

Mình đang xây Sarahhh Builds từ con số 0:
https://github.com/SarahhhBuilds
