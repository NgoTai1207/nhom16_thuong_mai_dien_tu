

Từ điển dữ liệu mô tả các bảng dữ liệu trong dự án, ý nghĩa từng cột theo cấu hình trong cau_hinh.yaml và các quy tắc kiểm tra rồi làm sạch dữ liệu.

## Tổng quan các nguồn dữ liệu

| Tên bảng trong dự án | Nguồn dữ liệu | Khóa / Cột nhận diện chính | Mục đích sử dụng |
| --- | --- | --- | --- |
| orders | Dữ liệu đơn hàng (data/raw) | ma_don_hang | Theo dõi vòng đời, trạng thái và các mốc thời gian của đơn hàng |
| order_items | Dữ liệu chi tiết sản phẩm trong đơn (data/raw) | ma_don_hang, thu_tu_san_pham | Tính giá trị sản phẩm, phí vận chuyển, nhà bán và hạn giao |
| holidays | Dữ liệu ngày lễ (data/external) | ngay | Nhận diện ngày lễ để đối chiếu với thời điểm đặt hoặc giao hàng |


##  Chi tiết các cột theo từng bảng

### 1. Bảng orders (Đơn hàng)

| Tên cột | Kiểu dữ liệu dự kiến | Ý nghĩa | Ghi chú / Quy tắc xử lý |
| --- | --- | --- | --- |
| ma_don_hang | Chuỗi (object / str) | Mã định danh duy nhất của đơn hàng | Không được để trống hoặc trùng lặp sau khi làm sạch |
| ma_khach_hang | Chuỗi (object / str) | Mã định danh khách hàng đặt đơn | Dùng để liên kết/thống kê theo khách hàng |
| trang_thai | Chuỗi (object / str) | Trạng thái đơn hàng (ví dụ: delivered, canceled, ...) | Kiểm tra phân phối giá trị và chuẩn hóa định dạng chữ |
| thoi_diem_dat_hang | Ngày giờ (datetime) | Thời điểm khách tạo đơn hàng | Dùng để lọc theo mốc thời gian (ví dụ: năm 2017) |
| thoi_diem_duyet | Ngày giờ (datetime) | Thời điểm thanh toán/đơn hàng được duyệt | Có thể thiếu ở một số đơn chưa duyệt hoặc bị hủy |
| thoi_diem_giao_cho_vc | Ngày giờ (datetime) | Thời điểm bàn giao cho đơn vị vận chuyển | Có thể thiếu ở đơn chưa giao hoặc đơn hủy |
| thoi_diem_khach_nhan | Ngày giờ (datetime) | Thời điểm khách hàng thực nhận hàng | Có thể thiếu ở đơn đang giao hoặc chưa giao thành công |
| ngay_du_kien_giao | Ngày giờ (datetime) | Thời điểm dự kiến giao hàng cho khách | Dùng để so sánh với thời điểm giao thực tế |

### 2. Bảng order_items (Chi tiết mặt hàng trong đơn)

| Tên cột | Kiểu dữ liệu dự kiến | Ý nghĩa | Ghi chú / Quy tắc xử lý |
| --- | --- | --- | --- |
| ma_don_hang | Chuỗi (object / str) | Mã đơn hàng tương ứng | Liên kết với bảng orders |
| thu_tu_san_pham | Số nguyên (int) | Số thứ tự sản phẩm trong cùng một đơn hàng | Phân biệt các dòng sản phẩm khác nhau của cùng một đơn |
| ma_san_pham | Chuỗi (object / str) | Mã định danh sản phẩm | Dùng để thống kê sản phẩm |
| ma_nha_ban | Chuỗi (object / str) | Mã định danh nhà bán hàng | Dùng để phân tích theo nhà bán |
| ngay_giao_cham_nhat | Ngày giờ (datetime) | Hạn chót nhà bán phải giao hàng cho đơn vị vận chuyển | Ép kiểu ngày giờ khi làm sạch |
| gia_tien | Số thực (float) | Giá bán của mặt hàng | Cần kiểm tra kiểu số và không có giá trị âm bất thường |
| phi_van_chuyen | Số thực (float) | Phí vận chuyển của mặt hàng | Cần kiểm tra kiểu số và không có giá trị âm bất thường |

### 3. Bảng holidays (Ngày lễ)

| Tên cột | Kiểu dữ liệu dự kiến | Ý nghĩa | Ghi chú / Quy tắc xử lý |
| --- | --- | --- | --- |
| ngay | Ngày (datetime / date) | Ngày diễn ra ngày lễ | Cần loại bỏ dòng trống hoàn toàn, xử lý dòng trùng và chuẩn hóa ngày (ghép năm nếu thiếu) |
| loai_ngay_le | Chuỗi (object / str) | Phân loại ngày lễ | Chuẩn hóa về chữ thường và loại bỏ khoảng trắng thừa |



##  Quy tắc kiểm tra và làm sạch chung

-Kiểm tra nạp dữ liệu (tests/test_nap.py): Kiểm tra tệp đầu vào đọc được thành DataFrame, đúng số dòng/cột kỳ vọng và đúng với tên cột tiếng Việt cấu hình trong cau_hinh.yaml
-Khảo sát ban đầu (notebooks/khao_sat_ban_dau.ipynb): Kiểm tra kích thước bảng (.shape), số dòng trống hoàn toàn, tổng số ô thiếu, số dòng trùng lặp, kiểu dữ liệu (.dtypes) và phân phối sơ bộ trước khi làm sạch
-Làm sạch dữ liệu: Xử lý dòng trống/dòng trùng (đặc biệt ở bảng holidays), ép kiểu ngày giờ và kiểu số (kiểu yyyy/mm/dd), chuẩn hóa chuỗi và lọc phạm vi dữ liệu theo yêu cầu




