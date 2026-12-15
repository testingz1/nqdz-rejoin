# Nqdz Rejoin: hướng dẫn cài trên cloud phone (Redfinger / UgPhone)

Tool chạy trong Termux, cần máy có **root**. Mỗi package Roblox (bản clone) là 1 acc.
Acc nào bị văng, crash, kick, treo hoặc app bị tắt thì tool tự mở lại đúng package, vào đúng game ID / link private server đã gán. Delta tự chạy Atlas và script heartbeat trong autoexec.

## Key

Tool cần key **Nqdz Rejoin**, mua trong bot Discord **Nqdz Hub** (bảng bán key, thanh toán VietQR).
- Mua xong, bot gửi sẵn lệnh cài có kèm key, chỉ cần dán vào Termux.
- Mỗi key dùng cho **1 cloud phone** và chỉ **1 tool chạy cùng lúc**. Đổi máy thì bấm **Reset HWID** trong bot.
- Muốn đổi key: xoá file `~/nqdz-rejoin/key.txt` rồi chạy `rejoin`, tool sẽ hỏi key mới.

## Cài lần đầu (1 lệnh)

Mở **Termux**, dán lệnh này:

```sh
. <(curl -fsSL https://raw.githubusercontent.com/testingz1/nqdz-rejoin/main/install.sh)
```

Có key từ bot thì dùng lệnh bot gửi (đã kèm key). Lệnh này cài python, tải tool về `~/nqdz-rejoin` và tạo lệnh tắt `rejoin`. Chạy lại lệnh này bất cứ lúc nào để cập nhật bản mới.

## Chạy tool

```sh
rejoin
```

Lần đầu máy hỏi quyền root (su) thì bấm **Grant / Cho phép** và chọn nhớ lựa chọn. Muốn vào thẳng auto rejoin, không qua menu: `rejoin --auto`

## Tự chạy khi khởi động (Termux:Boot)

Mở app **Termux:Boot** 1 lần, rồi dán vào Termux:

```sh
mkdir -p ~/.termux/boot && printf '#!/data/data/com.termux/files/usr/bin/sh\ntermux-wake-lock\nsleep 40\nrejoin --auto >> ~/nqdz-rejoin/boot.log 2>&1\n' > ~/.termux/boot/nqdz-rejoin.sh && chmod +x ~/.termux/boot/nqdz-rejoin.sh
```

(Hoặc chọn mục **8** trong menu, kết quả giống nhau. Chọn mục 8 lần nữa để tắt.)

## Cài đặt trong menu (làm 1 lần)

| Bước | Mục menu | Làm gì |
|---|---|---|
| 1 | **5** Đăng nhập bằng cookie | Bỏ qua nếu các package đã đăng nhập sẵn. Chọn kiểu 1 (dán từng cookie) hoặc 2 (đặt file `cookies.txt` cạnh `rejoin.py`, mỗi dòng 1 cookie, tool gán lần lượt cho các package bạn chọn). |
| 2 | **2** hoặc **3** | Chọn package theo số thứ tự (gõ `a` để chọn hết, `0` để xong). Mục 2: nhập game ID hoặc link server VIP riêng cho từng package. Mục 3: dùng chung 1 link cho tất cả. |
| 3 | **6** Cài script heartbeat | Tool chép `heartbeat.lua` vào thư mục `Delta/Autoexecute`. Script Atlas trong autoexec của bạn vẫn giữ nguyên. |
| 4 | **1** Bắt đầu auto rejoin | Màn hình hiện bảng Package / Username / Trạng thái. Bấm **Ctrl+C** để dừng. |

Game ID / link nhận được các dạng:
- `1537690962` (vào server thường của Bee Swarm)
- `https://www.roblox.com/games/1537690962/...?privateServerLinkCode=...`
- `https://www.roblox.com/share?code=...&type=Server`

## Tool nhận biết lỗi thế nào

- **App không chạy** (crash, bị tắt, máy giết app vì hết RAM): mở lại ngay.
- **Bị kick / mất kết nối** (ví dụ lỗi 278): script heartbeat ghi "kicked", tool đóng app rồi vào lại.
- **Treo hoặc Delta không inject**: file heartbeat không cập nhật quá 180 giây (sau 240 giây chờ vào game) thì mở lại.
- **Roblox báo acc không ở trong game** 2 lần liên tiếp: mở lại.
- Mỗi lần mở cách nhau ít nhất 20 giây để máy không bị lag.

Các con số này chỉnh ở mục **7** Cài đặt thời gian. Nếu máy yếu và vào game lâu thì tăng "Giây chờ vào game".

## Về cookie và bảo mật

- Cookie chỉ được ghi vào chính package đó trên cloud phone của bạn. Tool **không lưu cookie** vào `config.json` và **không gửi đi đâu** ngoài roblox.com (để kiểm tra acc và trạng thái In Game).
- File `cookies.txt` (nếu dùng) nên xoá sau khi đăng nhập xong: `rm ~/nqdz-rejoin/cookies.txt`.
- Roblox có thể đăng xuất cookie khi đổi IP nhiều. Nếu cột Username báo "cookie hỏng" thì đăng nhập lại ở mục 5.

## Lỗi thường gặp

- **Không tìm thấy package Roblox**: mở từng package clone 1 lần rồi thử lại.
- **Đăng nhập cookie xong app vẫn ở màn hình login**: mở package đó 1 lần cho tới màn hình login, đóng lại, rồi làm lại mục 5.
- **Bảng luôn báo "Treo / script không chạy"**: kiểm tra Delta có bật autoexec không, và trong `/sdcard/Delta/Workspace/RejoinHB/` có file `.txt` mới không. Nếu thư mục Delta ở chỗ khác thì đặt đường dẫn ở mục 7. Muốn tạm bỏ kiểm tra heartbeat thì tắt ở mục 7.
