# Phân tích sự khác biệt về số lượng đơn hàng và doanh thu giữa ngày lễ và ngày thường trên sàn thương mại điện tử Olist tại Brazil trong năm 2017

> **Đồ án cuối kỳ học phần MTH10605 — Python cho Khoa học Dữ liệu (Nhóm 16)**  
> **Quy trình xử lý:** Nạp dữ liệu CSV (`nap.py`) → Làm sạch & chuẩn hóa (`lam_sach_du_lieu.py`) → Hợp nhất 3 bảng (`ket_hop.py`) → Tổng hợp & phân tích (`phan_tich.py`) → Vẽ biểu đồ & xuất kết quả (`bieu_do.py`, `quy_trinh.py`)  
> *(Danh sách thành viên, phân công mô-đun và số lượng commit xem tại [`PHAN_CONG.md`](PHAN_CONG.md)).*

## Cau hoi phan tich

**Câu hỏi phân tích chính:**
> Số lượng đơn hàng và doanh thu trung bình mỗi ngày trong dịp lễ cao hơn hay thấp hơn bao nhiêu phần trăm so với ngày thường trên sàn thương mại điện tử Olist tại Brazil năm 2017?

Các câu hỏi cụ thể triển khai từ tổng quan đến chi tiết:
1. **Tổng quan năm 2017:** Trong năm 2017, Olist ghi nhận tổng cộng bao nhiêu đơn hàng và tổng doanh thu (tính trên các đơn có trạng thái `delivered`) là bao nhiêu, đồng thời số lượng đơn hàng và doanh thu trung bình mỗi ngày đạt mức nào?
2. **Số lượng đơn hàng theo từng tháng:** Số lượng đơn hàng trung bình mỗi ngày lễ và ngày thường trong từng tháng của năm 2017 biến động ra sao?
3. **Doanh thu theo từng tháng:** Doanh thu trung bình mỗi ngày lễ và ngày thường trong từng tháng của năm 2017 khác nhau như thế nào?
4. **So sánh tổng thể toàn năm 2017:** Trên phạm vi toàn năm 2017, số lượng đơn hàng trung bình mỗi ngày và doanh thu trung bình mỗi ngày vào dịp lễ cao hơn hay thấp hơn bao nhiêu phần trăm so với ngày thường?

## Nguon du lieu

Đồ án sử dụng và hợp nhất ba bảng dữ liệu thô định dạng CSV (khai báo đường dẫn tại `cau_hinh.yaml`):

| Tên bảng | Tệp dữ liệu | Vị trí lưu theo cấu hình | Quy mô gốc (dòng × cột) | Nguồn tải | Giấy phép sử dụng |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `orders` | `olist_orders_dataset.csv` | `data/raw/` | 99.441 × 8 | [Brazilian E-Commerce Public Dataset by Olist (Kaggle)](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) | CC BY-NC-SA 4.0 (học tập, nghiên cứu phi thương mại có ghi nguồn) |
| `items` | `olist_order_items_dataset.csv` | `data/raw/` | 112.650 × 7 | [Brazilian E-Commerce Public Dataset by Olist (Kaggle)](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) | CC BY-NC-SA 4.0 |
| `holidays` | `brazil_holiday_2017.csv` | `data/raw/` | 41 × 4 *(12 dòng trống)* | [Time and Date — Holidays in Brazil 2017](https://www.timeanddate.com/holidays/brazil/2017) | Dữ liệu lịch công khai phục vụ đối chiếu học tập |

*(Lưu ý: Dữ liệu gốc trong `data/raw/` luôn ở chế độ chỉ đọc và không bao giờ bị mã nguồn sửa đè).*

## Cach chay

### 1. Lấy mã nguồn và cài đặt môi trường ảo
Clone kho mã (hoặc giải nén tệp `.zip` đã nộp) rồi di chuyển vào thư mục gốc của dự án:

```bash
git clone https://github.com/NgoTai1207/nhom16_thuong_mai_dien_tu.git
cd nhom16_thuong_mai_dien_tu
```
Sau đó lần lượt thực hiện như sau:

**Trên Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Trên macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Đảm bảo phiên bản Python cài cho môi trường ảo là `Python 3.11.4`, có thể kiểm tra như sau:

**Trên Windows (PowerShell):**
```bash
python --version
```

**Trên macOS / Linux:**
```bash
python3 --version
```

Nếu không đúng phiên bản thì cài lại môi trường ảo.
### 2. Tải dữ liệu thô
Kiểm tra xem thư mục `data/raw/` có đủ ba tệp dữ liệu dưới đây hay chưa, nếu đã có sẵn dữ liệu thì bỏ qua bước này:
- `data/raw/olist_orders_dataset.csv`
- `data/raw/olist_order_items_dataset.csv`
- `data/raw/brazil_holiday_2017.csv`

Nếu chưa có thì truy cập link sau để tải về ba tệp dữ liệu:
[Tải dữ liệu](https://drive.google.com/drive/folders/1Nu7P-kpEvoUaymG-XCftKAaL7B5utw06?usp=sharing)

Sau khi tải về, giải nén (nếu có) và đặt ba tệp vào `data/raw/`
### 3. Chạy chương trình (qua điểm vào duy nhất `chay.py`)

Chạy toàn bộ quy trình từ dữ liệu thô đến biểu đồ, bảng kết quả, xuất file tổng hợp kết quả `tom_tat.json` và file lưu nhật ký `nhat_ky.log`:
```bash
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Chương trình hoàn tất sẽ in ra `[xong] tat-ca`

Hoặc chạy lẻ từng giai đoạn theo thứ tự (không xuất file tổng hợp kết quả `tom_tat.json`, chỉ có biểu đồ và bảng lưu tại `ket_qua`, `nhat_ky.log` chỉ lưu từng giai đoạn được thực hiện):
```bash
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

Mỗi giai đoạn hoàn tất sẽ lần lượt in ra màn hình:
```
[xong] nap
[xong] lam-sach
[xong] phan-tich
[xong] bieu-do
```

Không ghi `--cau_hinh cau_hinh.yaml` thì chương trình sử dụng cấu hình mặc định là `cau_hinh.yaml`

Nếu chương trình phát sinh lỗi thì trên màn hình sẽ in ra `[loi] ...`

### 4. Chạy bộ kiểm thử đơn vị
Toàn bộ 21 ca kiểm thử chạy độc lập trên 8 tệp mẫu nhỏ trong `tests/du_lieu_mau/`, không cần mạng và không phụ thuộc vào thư mục `data/`:

```bash
pytest -q
```

## Cau truc thu muc

```text
nhom16_thuong_mai_dien_tu/
├── README.md                        # Tài liệu mô tả dự án và hướng dẫn tái lập
├── PHAN_CONG.md                     # Bảng phân công thành viên và số commit khớp lịch sử Git
├── requirements.txt                 # Thư viện phụ thuộc ghim phiên bản chính xác
├── cau_hinh.yaml                    # Toàn bộ đường dẫn, danh sách cột và tham số biểu đồ
├── pytest.ini                       # Cấu hình đường dẫn nguồn và kiểm thử cho pytest
├── chay.py                          # Điểm vào duy nhất của chương trình (dùng argparse)
├── .gitignore                       # Danh sách tệp và thư mục loại trừ khỏi Git
├── data/
│   ├── raw/                         # Dữ liệu gốc chỉ đọc (orders, order_items, holidays)
│   ├── interim/                     # Dữ liệu trung gian (.parquet) sinh ra từ mã
│   └── processed/                   # Dữ liệu sạch sau khi hợp nhất 3 bảng (clean_data.csv)
├── src/
│   └── olist/
│       ├── __init__.py              # Xuất đúng 6 hàm giao diện công khai bắt buộc
│       ├── cau_hinh.py              # Đọc và kiểm tra tệp cau_hinh.yaml
│       ├── ngoai_le.py              # Cây lớp ngoại lệ riêng của chương trình
│       ├── lop_co_so.py             # Lớp trừu tượng NguonDuLieu (abc.ABC)
│       ├── nap.py                   # Các lớp con nạp dữ liệu và hàm nap_du_lieu()
│       ├── lam_sach_du_lieu.py      # Lớp BoLamSach, hàm lam_sach() và thong_ke_lam_sach()
│       ├── ket_hop.py               # Lớp BoKetHop hợp nhất 3 bảng dữ liệu
│       ├── phan_tich.py             # Lớp BoPhanTich, hàm tong_hop() và tra_loi_cau_hoi()
│       ├── bieu_do.py               # Lớp BoBieuDo và hàm ve_bieu_do()
│       └── quy_trinh.py             # Lớp QuyTrinhPhanTich điều phối toàn bộ quy trình
├── tests/
│   ├── du_lieu_mau/                 # 8 tệp CSV giả lập (< 100 KB) phục vụ kiểm thử độc lập
│   ├── test_nap.py                  # 4 ca kiểm thử cho khâu nạp dữ liệu
│   ├── test_lam_sach.py             # 6 ca kiểm thử (gồm kiểm thử bất biến tính tay) cho làm sạch
│   ├── test_phan_tich.py            # 9 ca kiểm thử cho tổng hợp và trả lời 4 câu hỏi
│   └── test_bieu_do.py              # 2 ca kiểm thử cho xuất biểu đồ và bảng kết quả
├── notebooks/
│   └── khao_sat_ban_dau.ipynb       # Notebook khảo sát sơ bộ dữ liệu thô ban đầu
├── ket_qua/
│   ├── hinh/                        # 4 biểu đồ kết quả (bieu_do_1.png .. bieu_do_4.png, 300 dpi)
│   ├── bang/                        # 4 bảng số liệu kết quả (bang_1.csv .. bang_4.csv)
│   ├── tom_tat.json                 # Tệp tổng hợp số liệu chính (mã hóa UTF-8)
│   └── nhat_ky.log                  # Nhật ký thực thi lần chạy gần nhất (dùng logging)
└── tai_lieu/
    ├── BAO_CAO.pdf                  # Báo cáo đồ án cuối kỳ
    ├── SLIDE.pdf                    # Tệp trình chiếu bảo vệ đồ án
    └── tu_dien_du_lieu.md           # Từ điển dữ liệu: tên cột, kiểu, ý nghĩa và quy tắc xử lý
```

## Danh sach lop

| Tên lớp | Tệp chứa lớp | Trách nhiệm trong một câu |
| :--- | :--- | :--- |
| `NguonDuLieu` | `src/olist/lop_co_so.py` | Lớp cơ sở trừu tượng (`ABC`) định nghĩa giao diện `nap()` và thuộc tính chung cho mọi nguồn dữ liệu đầu vào. |
| `NguonOrder` | `src/olist/nap.py` | Lớp kế thừa `NguonDuLieu` chịu trách nhiệm đọc tệp CSV đơn hàng (`orders`) và chuẩn hóa tên cột sang tiếng Việt. |
| `NguonOrderItem` | `src/olist/nap.py` | Lớp kế thừa `NguonDuLieu` chịu trách nhiệm đọc tệp CSV chi tiết mặt hàng (`items`) và chuẩn hóa tên cột sang tiếng Việt. |
| `NguonHoliday` | `src/olist/nap.py` | Lớp kế thừa `NguonDuLieu` chịu trách nhiệm đọc tệp CSV lịch ngày lễ Brazil (`holidays`) và chuẩn hóa tên cột sang tiếng Việt. |
| `BoLamSach` | `src/olist/lam_sach_du_lieu.py` | Lớp nhận diện loại bảng, làm sạch dữ liệu trên bản sao và thống kê số lượng khuyết tật đã xử lý. |
| `BoKetHop` | `src/olist/ket_hop.py` | Lớp tính tổng tiền sản phẩm theo từng mã đơn hàng và hợp nhất ba bảng `orders`, `items`, `holidays` thành bảng phân tích. |
| `BoPhanTich` | `src/olist/phan_tich.py` | Lớp tổng hợp chỉ tiêu đơn hàng, doanh thu theo nhóm yêu cầu và tính toán đáp số cho bốn câu hỏi nghiên cứu. |
| `BoBieuDo` | `src/olist/bieu_do.py` | Lớp chứa đối tượng `BoPhanTich` để dựng và lưu 4 biểu đồ `.png` cùng 3 bảng thống kê `.csv` vào thư mục đầu ra. |
| `QuyTrinhPhanTich` | `src/olist/quy_trinh.py` | Lớp điều phối tuần tự toàn bộ các giai đoạn từ nạp, làm sạch, kết hợp, phân tích, vẽ biểu đồ đến ghi nhật ký và xuất `tom_tat.json`. |
| `NgoaiLe` | `src/olist/ngoai_le.py` | Lớp ngoại lệ cơ sở kế thừa `Exception` làm gốc chung cho toàn bộ ngoại lệ nghiệp vụ do chương trình chủ động phát sinh. |
| `LoiNapDuLieu` | `src/olist/ngoai_le.py` | Ngoại lệ kế thừa `NgoaiLe` phát sinh khi tệp đầu vào không tồn tại, rỗng, sai định dạng CSV hoặc thiếu cột bắt buộc. |
| `LoiLamSach` | `src/olist/ngoai_le.py` | Ngoại lệ kế thừa `NgoaiLe` phát sinh khi bảng đưa vào khâu làm sạch bị rỗng, thiếu cột bắt buộc hoặc cột bắt buộc toàn giá trị thiếu. |
| `LoiKetHop` | `src/olist/ngoai_le.py` | Ngoại lệ kế thừa `NgoaiLe` phát sinh khi dữ liệu đầu vào hoặc danh sách cột giữ lại ở khâu hợp nhất bảng không hợp lệ. |
| `LoiPhanTich` | `src/olist/ngoai_le.py` | Ngoại lệ kế thừa `NgoaiLe` phát sinh khi bảng phân tích rỗng, sai định dạng ngày, thiếu nhóm so sánh hoặc chia cho mẫu số bằng 0. |
| `LoiVeBieuDo` | `src/olist/ngoai_le.py` | Ngoại lệ kế thừa `NgoaiLe` phát sinh khi bảng dữ liệu vẽ biểu đồ rỗng hoặc thiếu đường dẫn thư mục xuất đầu ra. |
| `LoiDocCauHinh` | `src/olist/ngoai_le.py` | Ngoại lệ kế thừa `NgoaiLe` phát sinh khi đường dẫn tệp cấu hình `cau_hinh.yaml` bị thiếu hoặc không hợp lệ. |
| `LoiQuyTrinh` | `src/olist/ngoai_le.py` | Ngoại lệ kế thừa `NgoaiLe` phát sinh khi thiếu đường dẫn đầu vào hoặc tệp trung gian trong lúc điều phối quy trình chạy. |

## Quyet dinh lam sach du lieu

Quy mô các bảng trước và sau khi làm sạch: `orders` từ `99.441 × 8` còn `45.101 × 8`; `items` giữ nguyên `112.650 × 7`; `holidays` từ `41 × 4` còn `29 × 4`. Bảng dưới đây tổng hợp các quyết định xử lý khớp trực tiếp với số liệu trong `thong_ke_lam_sach` của `ket_qua/tom_tat.json`:

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| :--- | :--- | :--- |
| **Giá trị thiếu (`gia_tri_thieu`):** `orders` xử lý **2.017** ô thiếu (cùng các ô trống mốc duyệt/giao ở đơn chưa hoàn tất); `holidays` có **48** ô thiếu (12 dòng trống hoàn toàn); `items` có **0** ô thiếu. | Xóa dòng trống hoàn toàn và dòng thiếu trường bắt buộc (`ma_don_hang`, `ngay_dat_hang`, `ma_san_pham`, `ma_nguoi_ban`, `gia_tien`, `ngay`); gán `0.0` nếu `phi_van_chuyen` thiếu; **giữ nguyên `NaT`** ở các mốc duyệt đơn và giao hàng bị trống trên đơn chưa hoàn tất. | Dòng trống hoặc thiếu khóa/giá bán không thể ghép bảng hay tính doanh thu; ngược lại, nếu dùng `dropna()` xóa toàn bộ dòng thiếu ngày giao hàng ở `orders` sẽ làm mất các đơn `canceled`, `processing`, `shipped`, gây hụt tổng nhu cầu đặt mua thực tế. |
| **Bản ghi trùng lặp (`ban_ghi_trung`):** `holidays` có **11** dòng trùng lặp (từ các dòng trống xen kẽ); `orders` có **0** mã đơn trùng; `items` có **0** dòng trùng toàn bộ. | Khử trùng theo khóa duy nhất `ma_don_hang` ở bảng `orders`; khử trùng toàn dòng ở hai bảng `items` và `holidays`. | Mỗi đơn hàng chỉ được đếm một lần ở `orders`, nhưng một đơn có thể chứa nhiều mặt hàng nên `ma_don_hang` lặp lại ở `items` là hợp lệ; nếu khử trùng `items` theo `ma_don_hang` sẽ làm mất sản phẩm và sai lệch nghiêm trọng doanh thu. |
| **Sai kiểu dữ liệu & lệch phạm vi năm (`kieu_sai`):** **492.297** ô ở `orders`, **112.650** ô ở `items`, **29** ô ở `holidays` lưu ngày tháng ở dạng chuỗi thô kèm giờ hoặc thiếu năm (`1 Jan`); `orders` trải dài 2016–2018. | Nối thêm `-2017` cho bảng `holidays`, chuyển toàn bộ cột thời gian sang `datetime64` chuẩn cấp ngày (`yyyy-mm-dd`) và lọc giữ năm `2017`; ép `gia_tien`, `phi_van_chuyen` sang `float64` (loại bỏ giá trị âm `< 0`) và `ma_san_pham_trong_don` sang `int`. | Nếu giữ dạng chuỗi kèm giờ `HH:MM:SS` sẽ không khớp được khóa ngày khi nối với `holidays` và sai lệch phép đếm ngày; chỉ giữ năm 2017 vì 2016 và 2018 không đủ 12 tháng, nếu gộp chung sẽ làm méo xu hướng theo tháng. |
| **Danh mục và chuỗi chưa chuẩn hóa (`danh_muc_chuan_hoa`):** **492.297** ô ở `orders`, **112.650** ô ở `items`, **58** ô ở `holidays` cần cắt khoảng trắng thừa, đồng nhất chữ thường hoặc chuẩn hóa định dạng ngày. | Cắt khoảng trắng hai đầu (`.str.strip()`) cho mọi cột chuỗi, đưa cột phân loại (`trang_thai`, `loai_ngay_le`) về chữ thường (`.str.lower()`), chuẩn hóa định dạng ngày về `yyyy-mm-dd`. | Tránh việc cùng một trạng thái như `" DELIVERED "` và `"delivered"` bị tách thành hai nhóm khác nhau, dẫn đến lọc sót doanh thu các đơn giao thành công. |
| **Khóa không khớp khi hợp nhất 3 bảng:** Đơn hàng trong `orders` không có mặt hàng tương ứng trong `items` (như đơn hủy sớm) hoặc đặt vào ngày không nằm trong `holidays`. | Tính tổng `gia_tien` theo `ma_don_hang` trên `items` trước, sau đó dùng `LEFT JOIN` từ `orders` sang bảng tổng tiền và sang `holidays`; điền `0` cho `tong_tien` thiếu và `"Ngay thuong"` cho `ten_ngay_le` thiếu. | Gộp `items` trước khi nối giữ nguyên chính xác 45.101 dòng đơn hàng (tránh nhân bản dòng cho đơn nhiều sản phẩm); dùng `LEFT JOIN` thay vì `INNER JOIN` giúp không làm mất các đơn đặt vào ngày thường hay đơn không có chi tiết sản phẩm. |

## Ket qua chinh

Toàn bộ con số dưới đây khớp tuyệt đối với `ket_qua/tom_tat.json` và các bảng trong `ket_qua/bang/`:

| Nhóm chỉ tiêu | Số ngày quan sát | Tổng đơn hàng (mọi trạng thái) | Đơn giao thành công (`delivered`) | Tổng doanh thu (BRL) | Đơn hàng TB/ngày | Doanh thu TB/ngày (BRL) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Toàn năm 2017 (Câu 1)** | 361 | 45.101 | 43.428 *(96,29%)* | 5.962.902,01 | 124,93 | 16.517,73 |
| **Ngày lễ (Câu 4)** | 28 | 2.729 | 2.602 | 366.569,94 | 97,46 | 13.091,78 |
| **Ngày thường (Câu 4)** | 333 | 42.372 | 40.826 | 5.596.332,07 | 127,24 | 16.805,80 |

- **Trả lời câu hỏi phân tích chính (Câu 4):** Trên phạm vi toàn năm 2017, số lượng đơn hàng trung bình mỗi ngày vào dịp lễ **thấp hơn 23,4%** (`-23,40%`) và doanh thu sản phẩm trung bình mỗi ngày vào dịp lễ **thấp hơn 22,1%** (`-22,10%`) so với ngày thường.
- **Biến động theo từng tháng (Câu 2 & Câu 3):**
  - Ở **11/12 tháng** (ngoại trừ tháng 3), cả số đơn hàng trung bình ngày và doanh thu trung bình ngày của ngày thường đều cao hơn ngày lễ *(tháng 1 và tháng 7 ghi nhận `0,00` ở ngày lễ do ngày 01/01 không phát sinh đơn đặt và tháng 7 không có ngày lễ trong bảng)*.
  - Cả hai nhóm ngày đều đạt đỉnh năm vào **tháng 11** (ngày thường: **259,41 đơn/ngày**, **33.359,00 BRL/ngày**; ngày lễ: **180,00 đơn/ngày**, **29.024,10 BRL/ngày**).
  - **Tháng 3** là tháng duy nhất ngày lễ vượt ngày thường (**109,00** so với **84,97 đơn/ngày**, +28,28%; **14.532,25** so với **11.383,94 BRL/ngày**, +27,66%); **tháng 12** có tỷ lệ sụt giảm ngày lễ sâu nhất (**91,50** so với **196,56 đơn/ngày**, -53,45%; **10.532,54** so với **25.329,74 BRL/ngày**, -58,42%).

## Moi truong

- **Phiên bản Python:** Python `3.11.4`
- **Hệ điều hành đã chạy kiểm chứng:** Windows 10 / Windows 11 (64-bit)
- **Các thư viện chính (ghim phiên bản trong `requirements.txt`):** `pandas==3.1.1`, `numpy==2.4.6`, `matplotlib==3.11.2`, `pyarrow==26.0.1`, `PyYAML==6.0.4`, `pytest==9.2.0`
