from pathlib import Path
import pandas as pd
import yaml
try:
    from lop_co_so import NguonDuLieu
except ImportError:
    from olist.lop_co_so import NguonDuLieu

TEP_CAU_HINH = Path("cau_hinh.yaml")

COT_ORDERS = {                                                  # Tu dien dinh nghia ten cot chuan tieng Viet cho bang orders
    "order_id": "ma_don_hang",
    "customer_id": "ma_khach_hang",
    "order_status": "trang_thai",
    "order_purchase_timestamp": "ngay_dat_hang",
    "order_approved_at": "thoi_gian_duyet_don",
    "order_delivered_carrier_date": "ngay_van_chuyen_kho",
    "order_delivered_customer_date": "ngay_giao_khach",
    "order_estimated_delivery_date": "ngay_du_kien",
}

COT_ORDER_ITEMS = {                                             # Tu dien dinh nghia ten cot chuan tieng Viet cho bang orders_items
    "order_id": "ma_don_hang",
    "order_item_id": "ma_san_pham_trong_don",
    "product_id": "ma_san_pham",
    "seller_id": "ma_nguoi_ban",
    "shipping_limit_date": "ngay_giao_cham_nhat",
    "price": "gia_tien",
    "freight_value": "phi_van_chuyen",
}

COT_HOLIDAYS = {                                                # Tu dien dinh nghia ten cot chuan tieng Viet cho bang holidays
    "date": "ngay",
    "unnamed: 1_level_1": "ngay_trong_tuan",
    "name": "ten_ngay_le",
    "type": "loai_ngay_le",
}

def doc_cau_hinh(duong_dan = TEP_CAU_HINH):
    """Doc tep cau hinh YAML va tra ve dict tham so."""
    
    p = Path(duong_dan)
    if not p.exists():
        raise FileNotFoundError(f"Loi: Khong tim thay tep cau hinh tai '{p}'.")
    noi_dung = p.read_text(encoding = "utf-8")            # Doc toan bo chu trong tep YAML thanh mot chuoi van ban
    du_lieu = yaml.safe_load(noi_dung)                  # Chuyen van ban da doc do thanh ngon dict cua python
    
    if du_lieu is None:
        return {}
    return du_lieu


def kiem_tra_tep_csv(duong_dan):
    """Kiem tra tep ton tai, dung dinh dang CSV va khong bi rong."""
    
    p = Path(duong_dan)
    if not p.exists():                                                      # Kiem tra ton tai tep
        raise FileNotFoundError(f"Loi: Khong tim thay tep tai '{p}'.")
    if p.suffix.lower() != ".csv":                                          # Kiem tra dung duoi .csv
        raise ValueError(f"Loi: Tep '{p.name}' sai dinh dang (yeu cau .csv).")
    if p.stat().st_size == 0:                                               # Kiem tra tep 0 byte hay la tep rong
        raise ValueError(f"Loi: Tep '{p.name}' rong.")


def doc_csv_tho(duong_dan, bo_dong_trong = False):
    """Doc du lieu CSV tho, kiem tra loi dinh dang va bang rong."""
    
    p = Path(duong_dan)
    kiem_tra_tep_csv(p)
    try:
        df = pd.read_csv(p, encoding = "utf-8-sig", skip_blank_lines = False)
    except Exception as loi:
        raise ValueError(f"Loi dinh dang khi doc tep '{p.name}': {loi}")
    
    if bo_dong_trong:                                                       # Xoa dong trong neu can
        df = xoa_dong_trong(df)
    if df.empty:                                                            # Kiem tra DataFrame rong
        raise ValueError(f"Loi: Du lieu trong tep '{p.name}' bi rong.")
    return df


def xoa_dong_trong(df):
    """Tra ve ban sao DataFrame da loai bo cac dong trong hoan toan."""
    
    return df.dropna(how = "all").copy()


def xu_ly_ten_cot(df, cot_bat_buoc):
    """Kiem tra cot bat buoc va chuan hoa ten cot sang tieng Viet."""
    
    kq = df.copy()
    ten_goc = {}
    for cot in kq.columns:                                                # Chuan hoa ten cot goc ve chu thuong
        ten = str(cot).strip().lower()
        ten_goc[ten] = cot

    ds_chon = []
    ten_moi = []
    for cot_en, cot_vi in cot_bat_buoc.items():                           # Kiem tra du cot va lap danh sach doi ten cac cot tu tieng Anh sang tieng Viet
        if cot_en not in ten_goc:
            raise ValueError(f"Loi: Thieu cot bat buoc '{cot_en}'.")
        ds_chon.append(ten_goc[cot_en])
        ten_moi.append(cot_vi)

    kq = kq[ds_chon].copy()                     # Loc lai cac cot va doi ten tieng Viet
    kq.columns = ten_moi
    return kq


class NguonOrder(NguonDuLieu):
    """Lop nap du lieu tu bang don hang orders."""

    def __init__(self, duong_dan):                                      # Goi khoi tao lop cha voi ten bang orders
        super().__init__(duong_dan, ten_bang = "orders")

    def nap(self):
        """Nap du lieu bang orders va doi ten cot sang tieng Viet."""
        
        df_tho = doc_csv_tho(self.duong_dan)                                # Doc tep CSV tho
        self.dataframe = xu_ly_ten_cot(df_tho, COT_ORDERS)                  # Kiem tra va doi ten cot
        return self.dataframe


class NguonOrderItem(NguonDuLieu):
    """Lop nap du lieu tu bang chi tiet don hang order_items."""

    def __init__(self, duong_dan):                                      # Goi khoi tao lop cha voi ten bang orders items
        super().__init__(duong_dan, ten_bang = "order_items")

    def nap(self):
        """Nap du lieu bang order_items va doi ten cot sang tieng Viet."""
        
        df_tho = doc_csv_tho(self.duong_dan)                                # Doc tep CSV tho
        self.dataframe = xu_ly_ten_cot(df_tho, COT_ORDER_ITEMS)             # Kiem tra va doi ten cot
        return self.dataframe


class NguonHoliday(NguonDuLieu):
    """Lop nap du lieu tu bang ngay le holidays."""

    def __init__(self, duong_dan):
        super().__init__(duong_dan, ten_bang = "holidays")                  # Goi khoi tao lop cha voi ten bang holidays

    def nap(self):
        """Nap du lieu bang holidays, bo dong trong va doi ten cot."""
        
        df_tho = doc_csv_tho(self.duong_dan, bo_dong_trong = True)            # Doc CSV tho va xoa cac dong trong
        self.dataframe = xu_ly_ten_cot(df_tho, COT_HOLIDAYS)                # Kiem tra va doi ten cot sang tieng Viet
        return self.dataframe


def chon_lop_nguon(duong_dan):
    """Doi chieu tep cau_hinh.yaml de chon dung lop cho nguon du lieu."""
    
    cau_hinh = doc_cau_hinh()                                                       # Doc cau_hinh.yaml thanh dict
    ds_duong_dan = cau_hinh.get("duong_dan", {})
    ten_tep = Path(duong_dan).name.lower()                                          # Tach ten cua tep tu duong dan

    if ten_tep == Path(ds_duong_dan.get("data_orders", "")).name.lower():           # Doi chieu xem cac ten tep co dung voi khai bao trong cau_hinh.yaml khong
        return NguonOrder
    if ten_tep == Path(ds_duong_dan.get("data_items", "")).name.lower():
        return NguonOrderItem
    if ten_tep == Path(ds_duong_dan.get("data_holidays", "")).name.lower():
        return NguonHoliday
    raise ValueError(f"Loi: Khong nhan dien duoc nguon du lieu cho tep '{ten_tep}'.")


def nap_du_lieu(duong_dan):
    """Chon dung lop theo cau hinh, tao doi tuong va goi nap()."""
    
    lop_nguon = chon_lop_nguon(duong_dan)                                   # Xac dinh class tuong ung voi ten tep
    doi_tuong = lop_nguon(duong_dan)                                        # Khoi tao doi tuong tu class da chon
    return doi_tuong.nap()                                                  # Goi phuong thuc nap() cua doi tuong

# Chay thu
if __name__ == "__main__":
    print("1. KIEM THU TRUONG HOP BINH THUONG")                         # Kiem tra cac truong hop binh thuong khong loi

    cau_hinh = doc_cau_hinh()
    ds_duong_dan = cau_hinh.get("duong_dan", {})

    # Kiem thu @classmethod tao_va_nap() va __repr__() tren 3 lop con
    nguon_orders = NguonOrder.tao_va_nap(ds_duong_dan["data_orders"])           # Khoi tao va nap nhanh bang nguon_orders
    print(f"{repr(nguon_orders)}")
    print(f"Cot orders: {list(nguon_orders.dataframe.columns)}" + "\n")  

    nguon_items = NguonOrderItem.tao_va_nap(ds_duong_dan["data_items"])         # Khoi tao va nap nhanh bang nguon_items
    print(f"{repr(nguon_items)}")
    print(f"Cot order_items: {list(nguon_items.dataframe.columns)}" + "\n")

    nguon_holidays = NguonHoliday.tao_va_nap(ds_duong_dan["data_holidays"])     # Khoi tao va nap nhanh bang holidays
    print(f"{repr(nguon_holidays)}")
    print(f"Cot holidays: {list(nguon_holidays.dataframe.columns)}" + "\n")
    
    # Kiem thu ham dieu phoi nap_du_lieu() tren ca 3 bang
    for khoa in ["data_orders", "data_items", "data_holidays"]:            # Duyet qua 3 duong dan trong cau_hinh.yaml
        df_nap = nap_du_lieu(ds_duong_dan[khoa])                            # Nap du lieu thong qua ham dieu phoi
        print(f"Ham nap_du_lieu('{khoa}') gom {len(df_nap)} dong. \n3 dong dau:")
        print(df_nap.head(3))                                               # In thu 3 dong dau cua tung bang
        print()

    print("\n" + "-" * 60 + "\n")

    print("2. KIEM THU CAC TRUONG HOP LOI DAU VAO")                         # Kiem tra thu cac truong hop loi dac biet

    # Loi 1: Khong tim thay file
    try:
        NguonOrder("data/raw/tep_khong_ton_tai.csv").nap()
    except FileNotFoundError as loi:
        print(f"Loi khong tim thay file -> {loi}" + "\n")

    # Loi 2: File sai dinh dang (khong phai .csv)
    tep_sai_duoi = Path("data/tam_sai.txt")
    tep_sai_duoi.write_text("noi dung gia", encoding = "utf-8")
    try:
        kiem_tra_tep_csv(tep_sai_duoi)
    except ValueError as loi:
        print(f"Loi sai dinh dang -> {loi}" + "\n")
    tep_sai_duoi.unlink()

    # Loi 3: File rong (0 byte)
    tep_rong = Path("data/tam_rong.csv")
    tep_rong.write_text("", encoding = "utf-8")
    try:
        kiem_tra_tep_csv(tep_rong)
    except ValueError as loi:
        print(f"Loi file rong -> {loi}" + "\n")
    tep_rong.unlink()

    # Loi 4: Thieu cot bat buoc
    tep_thieu_cot = Path("data/tam_thieu_cot.csv")
    tep_thieu_cot.write_text("order_id,customer_id\n1,2\n", encoding = "utf-8")
    try:
        NguonOrder(tep_thieu_cot).nap()
    except ValueError as loi:
        print(f"Loi thieu cot bat buoc -> {loi}")
    tep_thieu_cot.unlink()
