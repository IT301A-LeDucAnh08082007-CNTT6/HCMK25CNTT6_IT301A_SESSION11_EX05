# Phân tích và thiết kế mô phỏng hàng đợi giao dịch thanh toán MoMo

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Xem hàng đợi | Không có; đọc `PaymentQueue.requests` (`deque`) | Hiển thị mã giao dịch, số điện thoại, số tiền và tổng yêu cầu đang đợi | Hàng trống: in `Đang chờ: 0 yêu cầu` |
| `submit(queue, phone_text, amount_text)` | `PaymentQueue`, số điện thoại (`str`), số tiền (`str`) | Trả về tuple chứa `(mã, số điện thoại, số tiền)` và đưa vào đuôi deque | SĐT không chuẩn: `Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`; số tiền sai định dạng hoặc ngoài khoảng 1.000–50.000.000: `Số tiền phải là số nguyên từ 1.000 đến 50.000.000`. Dữ liệu lỗi không được bổ sung vào hàng |
| `process(queue, k_text)` | `PaymentQueue`, số lượng cần xử lý (`str`) | Trả về danh sách các yêu cầu lấy từ đầu theo đúng trật tự; nếu k vượt quá số lượng đang chờ thì lấy toàn bộ | k không hợp lệ: `Số yêu cầu phải là số nguyên dương`; hàng trống: `Không có yêu cầu đang chờ` |
| `bench_drain(sizes)` | Dãy kích thước nguyên dương n | Trả về danh sách tuple `(n, thời gian list, thời gian LinkedQueue, thời gian deque)` đơn vị ms | Thiếu dữ liệu đầu vào hoặc giá trị n không phù hợp |
| `memory_report(n)` | Số nguyên n | Trả về tuple `(getsizeof(list), getsizeof(deque))` khi chứa n số nguyên | Phụ thuộc phiên bản Python; chỉ đo lường dung lượng container, chưa tính các phần tử số nguyên bên trong |

## 2. Luồng chương trình

1. Tạo lập hàng đợi ban đầu bằng hàm `make_queue()`.
2. Trình bày thực đơn lựa chọn và tiếp nhận yêu cầu từ người dùng.
3. Nếu chọn 1, duyệt toàn bộ deque từ trái sang phải, xuất chi tiết từng yêu cầu, đếm số lượng và tổng giá trị.
4. Nếu chọn 2, nhận thông tin số điện thoại và số tiền; xác thực dữ liệu, cấp mã tự tăng rồi dùng `append` để đưa vào đuôi deque.
5. Nếu chọn 3, kiểm tra k là số nguyên dương và hàng không trống; thực hiện `popleft()` tối đa k lần và liệt kê các giao dịch đã xử lý.
6. Nếu chọn 4, chuẩn bị các cấu trúc list, `LinkedQueue`, deque trước thời điểm đo; chạy thời gian xả cạn từng cấu trúc, kế đó đo bộ nhớ qua `sys.getsizeof`.
7. Nếu chọn 5, in lời chào tạm biệt và dừng ứng dụng. Nếu thao tác sai, hiển thị cảnh báo lỗi và lặp lại menu.

## 3. Thời gian

| Cách | Lấy một phần tử (Big-O) | Lấy hết n phần tử (Big-O) |
|---|---|---|
| `list.pop(0)` | O(n), vì toàn bộ các phần tử phía sau phải dịch chuyển sang trái | O(n²), vì mỗi lần lấy phần tử đầu phải dời phần còn lại |
| `LinkedQueue.dequeue` | O(1), chỉ cập nhật con trỏ `head`, điều chỉnh `tail` khi cần và giảm kích thước | O(n), lấy n node liên tiếp, mỗi bước O(1) |
| `deque.popleft` | O(1) trung bình, lấy phần tử tại đầu deque | O(n), thực hiện n lần lấy đầu liên tục |

Môi trường kiểm định: **Python 3.13.5**.

Các số liệu dưới đây đại diện cho trung vị của 3 lần thực thi. Thời gian chỉ đo thao tác rút cạn; quá trình khởi tạo cấu trúc dữ liệu được thực hiện trước khi bấm giờ.

| n | list.pop(0) (ms) | LinkedQueue (ms) | deque (ms) |
|---:|---:|---:|---:|
| 20.000 | 38.14 | 2.91 | 0.62 |
| 40.000 | 175.29 | 6.35 | 1.43 |
| 80.000 | 679.89 | 11.96 | 2.74 |

Khi quy mô n tăng gấp đôi:
- Từ 20.000 lên 40.000: list tăng khoảng 4,60 lần; LinkedQueue tăng 2,18 lần; deque tăng 2,30 lần.
- Từ 40.000 lên 80.000: list tăng khoảng 3,88 lần; LinkedQueue tăng 1,88 lần; deque tăng 1,92 lần.

Kết quả thực nghiệm hoàn toàn tương thích với lý thuyết độ phức tạp: xả cạn bằng list tăng theo cấp số bình phương; LinkedQueue và deque tăng theo hàm tuyến tính.

## 4. Bộ nhớ

Đo lường bằng hàm `sys.getsizeof` với 80.000 phần tử số nguyên, chưa tính kích thước của bản thân các đối tượng số nguyên:

| Cấu trúc | Bộ nhớ |
|---|---:|
| list | 640.056 byte |
| deque | 660.760 byte |
| deque nhiều hơn list | 20.704 byte ≈ 20,22 KiB |

Kiểu list lưu trữ các tham chiếu trong một khối mảng liền kề và có dung lượng dự phòng nhất định. Cấu trúc deque phân bổ các phần tử thành các block liên kết nên phát sinh thêm chi phí quản lý block, khiến số byte đo được cao hơn list đôi chút.

Mô hình `LinkedQueue` tự xây dựng có lợi thế kiểm soát chặt chẽ node, head, tail và linh hoạt tùy biến. Tuy nhiên, mỗi phần tử cần một đối tượng node riêng biệt kèm tham chiếu `next`, đồng thời các lời gọi phương thức qua thông dịch Python làm tăng chi phí thời gian và bộ nhớ so với deque tích hợp sẵn của Python (`collections.deque`). Ngược lại, deque cung cấp sẵn thao tác thêm cuối và lấy đầu O(1) với hiệu năng cao, ít mã tự quản lý.

## 5. Kết luận

Ứng dụng thanh toán MoMo nên chọn `collections.deque` làm nền tảng hàng đợi: dùng `append` để tiếp nhận yêu cầu mới và `popleft` để xử lý các giao dịch cũ nhất. Giải pháp này đảm bảo nguyên tắc FIFO chuẩn xác, tốc độ xử lý hàng loạt O(n) rất nhanh vượt trội so với `list.pop(0)`, đồng thời tránh việc phải tự quản lý liên kết phức tạp như `LinkedQueue`. Khoảng chênh lệch bộ nhớ 20,22 KiB cho 80.000 phần tử là rất nhỏ bé so với hiệu năng xử lý và sự tinh gọn trong bảo trì hệ thống.
