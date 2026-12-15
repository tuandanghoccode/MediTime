# MediTime MT-04 · Tủ thuốc hẹn giờ

**Đúng giờ, trọn sức khỏe.**

Tên đề tài — Tủ thuốc hẹn giờ.

Bản dành cho ESP32 DevKit 38 chân dùng ESP32-WROOM-32, TFT ILI9341 dọc 240 × 320 và 4 MG90S. Web chạy trên ESP32. Giao diện, biểu tượng và phông TFT đã có sẵn trong sketch.

## Xem thử trên máy tính

Mở [bản mô phỏng](dist/index.html) hoặc [khung điện thoại](dist/mobile.html). Chọn **Thêm lịch**, nhập tên mẫu, đặt giờ hiện tại và chọn một ngăn để thử nhắc giờ. Tải lại trang sẽ khôi phục dữ liệu mẫu. Bản này chỉ mô phỏng thao tác, không phát lệnh đến tủ. Firmware thật khởi tạo với lịch trống khi bộ nhớ mới.

## Nạp bằng Arduino IDE

1. Giải nén toàn bộ gói. Mở [MediTime.ino](MediTime/MediTime.ino) trong Arduino IDE.
2. Cài **esp32 by Espressif Systems** phiên bản 3.3.12 trong Boards Manager. Cài **Adafruit ILI9341**, **Adafruit GFX Library** và **Adafruit BusIO** trong Library Manager.
3. Chọn **ESP32 Dev Module**, flash **4 MB**, phân vùng **Default 4MB with spiffs**, chọn đúng cổng USB và bấm **Upload**. Giữ chế độ xóa toàn bộ flash ở mức tắt nếu muốn giữ lịch đã lưu. Không cần nạp riêng trang web.
4. Kết nối điện thoại với Wi-Fi **MediTime** theo mã 10 ký tự trên TFT. Chọn tiếp tục kết nối nếu điện thoại cảnh báo mạng không có Internet. Mở [http://192.168.4.1](http://192.168.4.1). Ai có mã Wi-Fi và ở trong vùng phủ sóng đều có thể xem lịch và điều khiển cửa.
5. Kiểm tra đồng hồ trên TFT và trong **Cài đặt**. Khi tủ chưa có giờ, trang web lấy giờ từ điện thoại theo múi giờ Việt Nam UTC+7. Sau khi mất nguồn, cần mở lại web để đặt giờ trước khi tủ tiếp tục nhắc. Muốn tự lấy giờ qua Internet, khai báo HOME_SSID và HOME_PASSWORD của mạng 2,4 GHz trong `MediTime/settings.local.h` rồi nạp lại. Khi tủ đã kết nối mạng gia đình, dùng IP trên TFT và tài khoản admin cùng mã 8 ký tự ở cuối màn hình. Bản mặc định để trống cấu hình mạng gia đình.

## Đấu nối theo bản build

| Ngăn từ trên xuống | Tín hiệu MG90S | LED sáng mức LOW |
|---|---|---|
| 1 | GPIO 26 | GPIO 13 |
| 2 | GPIO 25 | GPIO 12 |
| 3 | GPIO 33 | GPIO 14 |
| 4 | GPIO 32 | GPIO 22 |

| TFT ILI9341 | GPIO |
|---|---|
| CS | 27 |
| RESET | 16 |
| DC | 17 |
| SDI / MOSI | 23 |
| SCK | 18 |
| SDO / MISO | 19 |

Chân LED của màn hình dùng cho đèn nền, độc lập với bốn LED ngăn. Bản này giữ cấu hình màn hình từ sketch thử. Nếu màn hình ngược chiều vỏ, đổi tft.setRotation(0) thành tft.setRotation(2) rồi biên dịch lại.

Chưa gán nút vật lý. Xác nhận trên web. Nếu đã đấu nút giữa GPIO 21 và GND, đặt CONFIRM_BUTTON thành 21 trong settings.local.h và biên dịch lại. Khi đang nhắc, nút sẽ mở ngăn. Khi ngăn theo lịch đang mở, nút xác nhận đã uống và đóng ngăn.

## Kiểm tra từng cửa trước khi bật tự mở

1. Thử khi tủ trống và tay đòn servo chưa gắn vào cửa. Trong **Cài đặt → Điều khiển cửa**, chọn từng ngăn. Xung mặc định khi đóng là 1000 µs và khi mở là 1900 µs. Đây là giá trị khởi đầu, chưa hiệu chuẩn với cơ cấu của bạn. Khi lưu cài đặt, servo chưa chạy.
2. Vào **Tổng quan → Ngăn thuốc**, chọn ngăn, thử **Mở ngăn** và **Đóng ngăn**. Kiểm tra đúng GPIO, chiều quay và hành trình. Có thể đảo hai giá trị để đổi chiều. Servo nhận xung khoảng 1,3 giây cho mỗi lệnh rồi ngừng giữ lực.
3. Kiểm tra lại khi đã gắn tay đòn, đảm bảo không bị kẹt và cửa giữ được vị trí sau khi ngừng xung. Chỉ bật **Tự mở đúng phút nhắc** ở từng ngăn đã kiểm tra. Đặt một lịch thử cách hiện tại hai phút để kiểm tra cùng TFT và LED.
4. Tủ chưa có cảm biến cửa. Trạng thái trên web cho biết lệnh đã gửi. Nếu mất nguồn lúc cửa đang hoạt động, hãy kiểm tra vị trí thực tế trước khi gửi lệnh đóng trên web.

## Cách nhắc giờ

Bốn chấm bên trái TFT ứng với ngăn 1–4 từ trên xuống. Chấm nháy vàng khi nhắc, sáng xanh khi có lệnh mở đang chờ đóng và màu xám khi tắt.

- Chọn **Thêm lịch**, nhập tên và ngăn, chọn **Hằng ngày** hoặc **Theo số ngày**. Ngày bắt đầu tính là ngày 1. Ví dụ ngày 15 đến hết ngày 19 là 5 ngày. Chọn **Thêm giờ** để cùng một lịch nhắc lúc 08:00 và 20:00. Mỗi giờ được xác nhận riêng.
- Sửa hoặc xóa từ bất kỳ giờ nào áp dụng cho cả nhóm. Muốn bỏ riêng một giờ, nhấn dấu × cạnh giờ đó rồi lưu. Tủ lưu tối đa 12 khung giờ, gồm cả lịch đã kết thúc. Xóa lịch đã kết thúc để giải phóng chỗ. Lịch cũ tiếp tục lặp hằng ngày cho đến khi bạn thay đổi.
- Trong 30 phút kể từ giờ hẹn, TFT và LED báo ngăn đến lượt. Khi đã gửi lệnh mở, LED sáng liên tục và tủ chờ xác nhận hoặc bỏ qua để đóng cửa. Tủ không tự đóng theo thời gian.
- Mỗi lần chỉ xử lý một cửa. Khi có nhiều lịch cùng giờ, tủ chọn lịch đầu theo thứ tự ô lưu. Xử lý các lịch còn lại trên web trong khoảng nhắc. Tủ không tự mở bù khi vừa đặt lại giờ, khi có lượt chờ trước hoặc khi đang bận.
- Lịch, cài đặt cửa và 16 lần xác nhận hoặc bỏ qua gần nhất nằm trong bộ nhớ NVS. Lịch hết 30 phút mà chưa mở hiển thị **Quá giờ** trong ngày. Nhật ký dựa vào thao tác của người dùng. Tủ không phát hiện việc lấy hay uống thuốc.

## Tệp kỹ thuật

- Sau khi chạy `bash tools/build.sh`, bin/9341 chứa các tệp nhị phân và flash_args. MediTime.ino.merged.bin là ảnh flash đầy đủ 4 MB tại địa chỉ 0x0. Ghi ảnh đầy đủ sẽ xóa dữ liệu NVS hiện có, gồm lịch và mã Wi-Fi. Ưu tiên dùng Arduino IDE khi cập nhật.
- Sau khi sửa web, chạy `python3 tools/pack.py` từ thư mục gói để tạo lại MediTime/page.h và bản mô phỏng. Phông chữ đã được tạo bằng font.py từ DejaVu Sans, giấy phép trong FONT-LICENSE.txt.
- Có thể dùng `bash tools/build.sh` với arduino-cli trong PATH và các thư viện trên. Chạy `python3 tests/verify.py` với Node.js và g++ để kiểm tra logic, mã web nhúng và vị trí các tệp trong ảnh flash. Các kiểm tra này chưa đánh giá phần cứng hay bố cục trong trình duyệt thực tế.
