# MediTime MT-04 — Tủ thuốc hẹn giờ

MediTime dùng ESP32 để nhắc giờ và chỉ đúng ngăn thuốc bằng màn hình TFT, đèn LED và bốn cửa điều khiển độc lập. Trang quản lý chạy trên tủ, có thể mở bằng trình duyệt điện thoại.

<p align="center">
  <img src="hardware/mechanical/Front.png" width="38%" alt="Mô hình bốn ngăn đóng">
  <img src="hardware/mechanical/Open.png" width="38%" alt="Mô hình mở một ngăn">
</p>

## Bắt đầu

- **Xem thử.** Tải repo rồi mở [firmware/dist/index.html](firmware/dist/index.html) trên máy. Dữ liệu mẫu được đặt lại khi tải lại trang.
- **Nạp ESP32.** Mở [MediTime.ino](firmware/MediTime/MediTime.ino) bằng Arduino IDE. Xem [hướng dẫn nạp, đặt giờ và hiệu chỉnh cửa](firmware/README.md).
- **Đấu mạch.** Xem [sơ đồ tổng hợp](hardware/electronics/MT04.pdf) và các sơ đồ [nguồn](hardware/electronics/power.png), [TFT](hardware/electronics/spi.png), [servo](hardware/electronics/servo.png), [LED](hardware/electronics/led.png).
- **In và lắp.** [Hướng dẫn R5.1](hardware/mechanical/README.md) và [bốn bàn in STL](hardware/mechanical/Print). In A, B, D mỗi tệp một lần và C hai lần để đủ 21 chi tiết.
- **Hồ sơ.** [Báo cáo kỹ thuật](docs/Tu-thuoc-hen-gio.pdf) gồm thiết kế, mô phỏng, thử nghiệm và phụ lục. Mini180 là tên cũ trong hồ sơ CAD.

## Lịch uống

Một nhóm giờ có thể lặp hằng ngày hoặc theo số ngày tính cả ngày bắt đầu. Ví dụ chọn 08:00 và 20:00 trong 5 ngày sẽ tạo 10 lượt nhắc. Mỗi giờ được xác nhận riêng. Tủ lưu tối đa 12 khung giờ và 16 lần xử lý gần nhất.

![Trang tổng quan với dữ liệu mô phỏng](docs/home.png)

## Phần cứng

| Ngăn từ trên xuống | Servo MG90S | LED sáng mức thấp |
| --- | --- | --- |
| 1 | GPIO26 | GPIO13 |
| 2 | GPIO25 | GPIO12 |
| 3 | GPIO33 | GPIO14 |
| 4 | GPIO32 | GPIO22 |

- ESP32-WROOM-32, DevKit 38 chân. Màn hình ILI9341 dọc 240 × 320.
- Nguồn 12 V qua XL4015 xuống 5 V, chia nhánh cho bo và các servo. Bốn LED lấy 3,3 V qua bốn điện trở 220 Ω. Xác minh nguồn VCC và đèn nền theo module TFT thực tế.
- Kích thước tủ 180 × 100 × 240 mm. Các ảnh lắp ráp là mô hình SolidCraft.

## Cấu hình riêng

Mặc định tủ phát Wi-Fi **MediTime**. Kết nối theo mã trên TFT rồi mở [trang nội bộ](http://192.168.4.1). Nếu muốn dùng mạng gia đình, tạo tệp `firmware/MediTime/settings.local.h` trước khi biên dịch. Tệp này được Git bỏ qua.

```cpp
#define HOME_SSID "TEN_MANG_2G4"
#define HOME_PASSWORD "MAT_KHAU_RIENG"
```

Không chia sẻ tệp nhị phân đã nhúng thông tin mạng riêng. Sau khi mất nguồn, kiểm tra đồng hồ trên TFT và mở web để đồng bộ nếu tủ chưa lấy được giờ.

## Kiểm tra từ mã nguồn

Cần Arduino CLI với ESP32 core và thư viện theo hướng dẫn firmware, Python 3, Node.js và g++. Phép đối chiếu STL cần thêm NumPy.

```sh
cd firmware
bash tools/build.sh
python3 tests/verify.py
python3 tests/dots.py
cd ../hardware/mechanical
python3 Audit/compare.py
```

Chế độ tự mở tắt mặc định. Kiểm tra hành trình từng cửa khi tủ trống. Tủ chưa có cảm biến xác nhận vị trí cửa hay việc lấy thuốc. Nhật ký ghi nhận phản hồi của người dùng.

## Nguồn và giấy phép

Xem [MIT](LICENSE) cho mã dự án, [giấy phép phông chữ](firmware/FONT-LICENSE.txt) và [nguồn mô hình MG90S, tay đòn](hardware/mechanical/README.md) cho tài nguyên bên thứ ba.
