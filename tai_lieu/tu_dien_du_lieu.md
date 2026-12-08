Từ điển dữ liệu mô tả các bảng dữ liệu trong dự án, ý nghĩa từng cột theo cấu hình trong cau_hinh.yaml và các quy tắc kiểm tra rồi làm sạch dữ liệu.

## Tổng quan các nguồn dữ liệu

| Tên bảng trong dự án | Nguồn dữ liệu | Khóa / Cột nhận diện chính | Mục đích sử dụng |
| --- | --- | --- | --- |
| orders | Dữ liệu đơn hàng (data/raw) | ma_don_hang | Theo dõi vòng đời, trạng thái và các mốc thời gian của đơn hàng |
| order_items | Dữ liệu chi tiết sản phẩm trong đơn (data/raw) | ma_don_hang, ma_san_pham_trong_don | Tính giá trị sản phẩm, phí vận chuyển, nhà bán và hạn giao |
| holidays | Dữ liệu ngày lễ (data/external) | ngay | Nhận diện ngày lễ để đối chiếu với thời điểm đặt hoặc giao hàng |


## Chi tiết các cột theo từng bảng

### 1. Bảng orders (Đơn hàng)

| Tên cột trước Việt hóa | Tên cột sau Việt hóa | Kiểu dữ liệu dự kiến | Ý nghĩa | Ghi chú / Quy tắc xử lý |
| --- | --- | --- | --- | --- |
| order_id | ma_don_hang | Chuỗi (object / str) | Mã định danh duy nhất của đơn hàng | Không được để trống hoặc trùng lặp sau khi làm sạch |
| customer_id | ma_khach_hang | Chuỗi (object / str) | Mã định danh khách hàng đặt đơn | Dùng để liên kết/thống kê theo khách hàng |
| order_status | trang_thai | Chuỗi (object / str) - Cột phân loại | Trạng thái đơn hàng (ví dụ: delivered, canceled, ...) | Kiểm tra phân phối giá trị và chuẩn hóa định dạng chữ |
| order_purchase_timestamp | ngay_dat_hang | Ngày giờ (datetime) | Thời điểm khách tạo đơn hàng | Dùng để lọc theo mốc thời gian (ví dụ: năm 2017) |
| order_approved_at | thoi_gian_duyet_don | Ngày giờ (datetime) | Thời điểm thanh toán/đơn hàng được duyệt | Có thể thiếu ở một số đơn chưa duyệt hoặc bị hủy |
| order_delivered_carrier_date | ngay_van_chuyen_kho | Ngày giờ (datetime) | Thời điểm bàn giao cho đơn vị vận chuyển | Có thể thiếu ở đơn chưa giao hoặc đơn hủy |
| order_delivered_customer_date | ngay_giao_khach | Ngày giờ (datetime) | Thời điểm khách hàng thực nhận hàng | Có thể thiếu ở đơn đang giao hoặc chưa giao thành công |
| order_estimated_delivery_date | ngay_du_kien | Ngày giờ (datetime) | Thời điểm dự kiến giao hàng cho khách | Dùng để so sánh với thời điểm giao thực tế |

Ý nghĩa các giá trị trong cột phân loại trang_thai:

- delivered: Đơn hàng đã giao thành công tới khách hàng (được dùng để tính doanh thu theo cấu hình).
- shipped: Đơn hàng đã bàn giao cho đơn vị vận chuyển nhưng chưa giao tới khách.
- processing: Đơn hàng đang trong quá trình xử lý/chuẩn bị hàng.
- approved / invoiced / created: Đơn hàng mới tạo, đã duyệt hoặc đã xuất hóa đơn, chưa xuất kho.
- canceled: Đơn hàng đã bị hủy.
- unavailable: Đơn hàng không khả dụng / không có hàng để giao.

### 2. Bảng order_items (Chi tiết mặt hàng trong đơn)

| Tên cột trước Việt hóa | Tên cột sau Việt hóa | Kiểu dữ liệu dự kiến | Ý nghĩa | Ghi chú / Quy tắc xử lý |
| --- | --- | --- | --- | --- |
| order_id | ma_don_hang | Chuỗi (object / str) | Mã đơn hàng tương ứng | Liên kết với bảng orders |
| order_item_id | ma_san_pham_trong_don | Số nguyên (int) | Số thứ tự sản phẩm trong cùng một đơn hàng | Phân biệt các dòng sản phẩm khác nhau của cùng một đơn |
| product_id | ma_san_pham | Chuỗi (object / str) | Mã định danh sản phẩm | Dùng để thống kê sản phẩm |
| seller_id | ma_nguoi_ban | Chuỗi (object / str) | Mã định danh nhà bán hàng | Dùng để phân tích theo nhà bán |
| shipping_limit_date | ngay_giao_cham_nhat | Ngày giờ (datetime) | Hạn chót nhà bán phải giao hàng cho đơn vị vận chuyển | Ép kiểu ngày giờ khi làm sạch |
| price | gia_tien | Số thực (float) | Giá bán của mặt hàng | Cần kiểm tra kiểu số và không có giá trị âm bất thường |
| freight_value | phi_van_chuyen | Số thực (float) | Phí vận chuyển của mặt hàng | Cần kiểm tra kiểu số và không có giá trị âm bất thường |

### 3. Bảng holidays (Ngày lễ)

| Tên cột trước Việt hóa | Tên cột sau Việt hóa | Kiểu dữ liệu dự kiến | Ý nghĩa | Ghi chú / Quy tắc xử lý |
| --- | --- | --- | --- | --- |
| Date | ngay | Ngày (datetime / date) | Ngày/tháng diễn ra sự kiện hoặc ngày lễ | Loại bỏ dòng trống hoàn toàn, xử lý dòng trùng, ghép năm phân tích (2017) và chuẩn hóa ngày |
| Unnamed: 1_level_1 | ngay_trong_tuan | Chuỗi (object / str) | Thứ trong tuần (Monday–Sunday) | Chuẩn hóa chuỗi, loại bỏ khoảng trắng thừa; tên cột gốc trong CSV là Unnamed: 1_level_1 |
| Name | ten_ngay_le | Chuỗi (object / str) | Tên ngày lễ hoặc mốc mùa | Làm sạch khoảng trắng thừa; dùng để đối chiếu sau khi kết hợp dữ liệu |
| Type | loai_ngay_le | Chuỗi (object / str) - Cột phân loại | Phân loại ngày theo dữ liệu nguồn | Chuẩn hóa định dạng chữ/khoảng trắng và đối chiếu sang nhóm ngày lễ/ngày thường |

Ý nghĩa các giá trị trong cột phân loại Type (trước Việt hóa):

- National Holiday: Ngày lễ cấp quốc gia.
- Government Holiday: Ngày nghỉ/ngày lễ theo quy định nhà nước/chính phủ (hoặc nghỉ theo khung giờ ghi trong tên sự kiện).
- Observance: Ngày kỷ niệm/ngày lễ quan sát truyền thống.
- Season: Mốc thời tiết/thiên văn theo mùa (như Equinox, Solstice).


## Quy tắc kiểm tra và làm sạch chung

- Kiểm tra nạp dữ liệu (tests/test_nap.py): Kiểm tra tệp đầu vào đọc được thành DataFrame, đúng số dòng/cột kỳ vọng và đúng với tên cột tiếng Việt cấu hình trong cau_hinh.yaml.
- Khảo sát ban đầu (notebooks/khao_sat_ban_dau.ipynb): Kiểm tra kích thước bảng (.shape), số dòng trống hoàn toàn, tổng số ô thiếu, số dòng trùng lặp, kiểu dữ liệu (.dtypes) và phân phối sơ bộ trước khi làm sạch
- Làm sạch dữ liệu: Xử lý dòng trống/dòng trùng (đặc biệt ở bảng holidays), ép kiểu ngày giờ và kiểu số (kiểu yyyy/mm/dd), chuẩn hóa chuỗi và lọc phạm vi dữ liệu theo yêu cầu