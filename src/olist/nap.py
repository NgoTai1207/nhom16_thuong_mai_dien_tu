from pathlib import Path
import pandas as pd
try:
    from lop_co_so import NguonDuLieu
except ImportError:
    from olist.lop_co_so import NguonDuLieu


COT_ORDERS: dict[str, str] = {                                  # Tu dien dinh nghia ten cot chuan tieng Viet cho bang orders
    "order_id": "ma_don_hang",
    "customer_id": "ma_khach_hang",
    "order_status": "trang_thai",
    "order_purchase_timestamp": "ngay_dat_hang",
    "order_approved_at": "thoi_gian_duyet_don",
    "order_delivered_carrier_date": "ngay_van_chuyen_kho",
    "order_delivered_customer_date": "ngay_giao_khach",
    "order_estimated_delivery_date": "ngay_du_kien",
}

COT_ORDER_ITEMS: dict[str, str] = {                             # Tu dien dinh nghia ten cot chuan tieng Viet cho bang orders_items
    "order_id": "ma_don_hang",
    "order_item_id": "ma_san_pham_trong_don",
    "product_id": "ma_san_pham",
    "seller_id": "ma_nguoi_ban",
    "shipping_limit_date": "ngay_giao_cham_nhat",
    "price": "gia_tien",
    "freight_value": "phi_van_chuyen",
}

COT_HOLIDAYS: dict[str, str] = {                                # Tu dien dinh nghia ten cot chuan tieng Viet cho bang holidays
    "date": "ngay",
    "unnamed: 1_level_1": "ngay_trong_tuan",
    "name": "ten_ngay_le",
    "type": "loai_ngay_le",
}


def kiem_tra_tep_csv(duong_dan: Path | str) -> None:
    """Kiem tra tep ton tai, dung dinh dang CSV va khong bi rong.

    Tham so:
        duong_dan: Duong dan toi tep CSV can kiem tra.
    Tra ve: None.
    Ngoai le: LoiNapDuLieu neu tep khong ton tai, sai duoi .csv hoac rong 0 byte.
    """
    p = Path(duong_dan)
    if not p.exists():                                                      # Kiem tra ton tai tep
        raise LoiNapDuLieu(f"Khong tim thay tep tai '{p}'.")
    if p.suffix.lower() != ".csv":                                          # Kiem tra dung duoi .csv
        raise LoiNapDuLieu(f"Tep '{p.name}' sai dinh dang (yeu cau .csv).")
    if p.stat().st_size == 0:                                               # Kiem tra tep 0 byte hay la tep rong
        raise LoiNapDuLieu(f"Tep '{p.name}' rong.")

def doc_csv_tho(duong_dan: Path | str, bo_dong_trong: bool = False) -> pd.DataFrame:
    """Doc du lieu CSV tho, kiem tra loi dinh dang va bang rong.

    Tham so:
        duong_dan: Duong dan toi tep CSV can doc.
        bo_dong_trong: Co loai bo cac dong trong hoan toan hay khong (mac dinh False).
    Tra ve: Bang du lieu pd.DataFrame doc duoc tu tep CSV.
    Ngoai le: LoiNapDuLieu neu tep khong hop le, loi cu phap CSV hoac bang rong.
    """
    p = Path(duong_dan)
    kiem_tra_tep_csv(p)
    try:
        df = pd.read_csv(p, encoding = "utf-8-sig", skip_blank_lines = False)
    except Exception as loi:
        raise LoiNapDuLieu(f"Loi dinh dang khi doc tep '{p.name}': {loi}")

    if bo_dong_trong:                                                       # Xoa dong trong neu can
        df = xoa_dong_trong(df)
    if df.empty:                                                            # Kiem tra DataFrame rong
        raise LoiNapDuLieu(f"Du lieu trong tep '{p.name}' bi rong.")
    return df


def xoa_dong_trong(df: pd.DataFrame) -> pd.DataFrame:
    """Tra ve ban sao DataFrame da loai bo cac dong trong hoan toan.

    Tham so:
        df: Bang du lieu pd.DataFrame dau vao can loai bo dong trong.
    Tra ve: Ban sao pd.DataFrame da xoa cac dong khuyet toan bo gia tri.
    Ngoai le: Khong co.
    """
    return df.dropna(how = "all").copy()


def xu_ly_ten_cot(df: pd.DataFrame, cot_bat_buoc: dict[str, str]) -> pd.DataFrame:
    """Kiem tra cot bat buoc va chuan hoa ten cot sang tieng Viet.

    Tham so:
        df: Bang du lieu pd.DataFrame tho ban dau.
        cot_bat_buoc: Tu dien anh xa ten cot tieng Anh sang ten cot chuan tieng Viet.
    Tra ve: Bang pd.DataFrame da loc dung cot va doi ten sang tieng Viet.
    Ngoai le: LoiNapDuLieu neu thieu bat ky cot bat buoc nao trong cot_bat_buoc.
    """
    kq = df.copy()
    ten_goc: dict[str, str] = {}
    for cot in kq.columns:                                                # Chuan hoa ten cot goc ve chu thuong
        ten = str(cot).strip().lower()
        ten_goc[ten] = cot

    ds_chon: list[str] = []
    ten_moi: list[str] = []
    for cot_en, cot_vi in cot_bat_buoc.items():                           # Kiem tra du cot va lap danh sach doi ten cac cot tu tieng Anh sang tieng Viet
        if cot_en not in ten_goc:
            raise LoiNapDuLieu(f"Thieu cot bat buoc '{cot_en}'.")
        ds_chon.append(ten_goc[cot_en])
        ten_moi.append(cot_vi)

    kq = kq[ds_chon].copy()                     # Loc lai cac cot va doi ten tieng Viet
    kq.columns = ten_moi
    return kq


class NguonOrder(NguonDuLieu):
    """Lop nap du lieu tu bang don hang orders.

    Thuoc tinh:
        ten_bang: Ten bang du lieu duoc gan co dinh la 'orders'.
        duong_dan: Duong dan toi tep CSV don hang.
        dataframe: Bang du lieu pd.DataFrame sau khi nap va chuan hoa cot.
    """

    def __init__(self, duong_dan: Path | str) -> None:
        """Khoi tao doi tuong nguon du lieu cho bang orders.

        Tham so:
            duong_dan: Duong dan toi tep olist_orders_dataset.csv.
        Tra ve: None.
        Ngoai le: Khong co.
        """
        super().__init__(duong_dan, ten_bang = "orders")

    def nap(self) -> pd.DataFrame:
        """Nap du lieu bang orders va doi ten cot sang tieng Viet.

        Tham so: Khong co.
        Tra ve: Bang pd.DataFrame cua orders da chuan hoa ten cot tieng Viet.
        Ngoai le: LoiNapDuLieu neu tep khong hop le hoac thieu cot bat buoc.
        """
        df_tho = doc_csv_tho(self.duong_dan)                                # Doc tep CSV tho
        self.dataframe = xu_ly_ten_cot(df_tho, COT_ORDERS)                  # Kiem tra va doi ten cot
        return self.dataframe


class NguonOrderItem(NguonDuLieu):
    """Lop nap du lieu tu bang chi tiet don hang order_items.

    Thuoc tinh:
        ten_bang: Ten bang du lieu duoc gan co dinh la 'order_items'.
        duong_dan: Duong dan toi tep CSV chi tiet don hang.
        dataframe: Bang du lieu pd.DataFrame sau khi nap va chuan hoa cot.
    """

    def __init__(self, duong_dan: Path | str) -> None:
        """Khoi tao doi tuong nguon du lieu cho bang order_items.

        Tham so:
            duong_dan: Duong dan toi tep olist_order_items_dataset.csv.
        Tra ve: None.
        Ngoai le: Khong co.
        """
        super().__init__(duong_dan, ten_bang = "order_items")

    def nap(self) -> pd.DataFrame:
        """Nap du lieu bang order_items va doi ten cot sang tieng Viet.

        Tham so: Khong co.
        Tra ve: Bang pd.DataFrame cua order_items da chuan hoa ten cot tieng Viet.
        Ngoai le: LoiNapDuLieu neu tep khong hop le hoac thieu cot bat buoc.
        """
        df_tho = doc_csv_tho(self.duong_dan)                                # Doc tep CSV tho
        self.dataframe = xu_ly_ten_cot(df_tho, COT_ORDER_ITEMS)             # Kiem tra va doi ten cot
        return self.dataframe


class NguonHoliday(NguonDuLieu):
    """Lop nap du lieu tu bang ngay le holidays.

    Thuoc tinh:
        ten_bang: Ten bang du lieu duoc gan co dinh la 'holidays'.
        duong_dan: Duong dan toi tep CSV ngay le.
        dataframe: Bang du lieu pd.DataFrame sau khi bo dong trong va doi ten cot.
    """

    def __init__(self, duong_dan: Path | str) -> None:
        """Khoi tao doi tuong nguon du lieu cho bang holidays.

        Tham so:
            duong_dan: Duong dan toi tep brazil_holiday_2017.csv.
        Tra ve: None.
        Ngoai le: Khong co.
        """
        super().__init__(duong_dan, ten_bang = "holidays")                  # Goi khoi tao lop cha voi ten bang holidays

    def nap(self) -> pd.DataFrame:
        """Nap du lieu bang holidays, bo dong trong va doi ten cot.

        Tham so: Khong co.
        Tra ve: Bang pd.DataFrame cua holidays da bo dong trong va chuan hoa cot.
        Ngoai le: LoiNapDuLieu neu tep khong hop le hoac thieu cot bat buoc.
        """
        df_tho = doc_csv_tho(self.duong_dan, bo_dong_trong = True)            # Doc CSV tho va xoa cac dong trong
        self.dataframe = xu_ly_ten_cot(df_tho, COT_HOLIDAYS)                # Kiem tra va doi ten cot sang tieng Viet
        return self.dataframe

class LoiNapDuLieu(Exception):
    """Ngoai le tu dinh nghia cho cac loi trong qua trinh nap du lieu.

    Thuoc tinh:
        thong_bao: Chuoi mo ta chi tiet nguyen nhan gay ra loi nap du lieu.
    """

    def __init__(self, thong_bao: str) -> None:
        """Khoi tao doi tuong ngoai le voi thong bao loi cu the.

        Tham so:
            thong_bao: Noi dung mo ta loi phat sinh khi nap du lieu.
        Tra ve: None.
        Ngoai le: Khong co.
        """
        super().__init__(thong_bao)
        self.thong_bao = thong_bao

def chon_lop_nguon(duong_dan: Path | str) -> type[NguonDuLieu]:
    """Doi chieu ten tep du lieu de chon dung lop nguon tuong ung.

    Tham so:
        duong_dan: Duong dan toi tep du lieu can xac dinh lop xu ly.
    Tra ve: Lop con ke thua NguonDuLieu tuong ung voi ten tep dau vao.
    Ngoai le: LoiNapDuLieu neu ten tep khong khop voi bat ky nguon du lieu nao.
    """
    ten_tep = Path(duong_dan).stem.lower()                                  # Lay ten tep khong bao gom phan mo rong

    if "order_items" in ten_tep or "items" in ten_tep:                      # Kiem tra order_items truoc de tranh trung tu khoa 'orders'
        return NguonOrderItem
    if "orders" in ten_tep or "order" in ten_tep:
        return NguonOrder
    if "holiday" in ten_tep:
        return NguonHoliday
    raise LoiNapDuLieu(f"Khong nhan dien duoc nguon du lieu cho tep '{Path(duong_dan).name}'.")

def nap_du_lieu(duong_dan: Path | str) -> pd.DataFrame:
    """Chon dung lop nguon, tao doi tuong va goi nap().

    Tham so:
        duong_dan: Duong dan toi tep du lieu CSV can nap.
    Tra ve: Bang pd.DataFrame da duoc nap va chuan hoa ten cot tieng Viet.
    Ngoai le: LoiNapDuLieu neu qua trinh nhan dien hoac nap du lieu gap loi.
    """
    lop_nguon = chon_lop_nguon(duong_dan)                                   # Xac dinh class tuong ung voi ten tep
    doi_tuong = lop_nguon(duong_dan)                                        # Khoi tao doi tuong tu class da chon
    return doi_tuong.nap()                                            # Goi phuong thuc nap() cua doi tuong


# Chay thu
if __name__ == "__main__":
    print("1. KIEM THU TRUONG HOP BINH THUONG")                         # Kiem tra cac truong hop binh thuong khong loi

    ds_duong_dan: dict[str, str] = {
        "data_orders": "data/raw/olist_orders_dataset.csv",
        "data_items": "data/raw/olist_order_items_dataset.csv",
        "data_holidays": "data/external/brazil_holiday_2017.csv",
    }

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
    except LoiNapDuLieu as loi:
        print(f"Loi khong tim thay file -> {loi}" + "\n")

    # Loi 2: File sai dinh dang (khong phai .csv)
    tep_sai_duoi = Path("data/tam_sai.txt")
    tep_sai_duoi.write_text("noi dung gia", encoding = "utf-8")
    try:
        kiem_tra_tep_csv(tep_sai_duoi)
    except LoiNapDuLieu as loi:
        print(f"Loi sai dinh dang -> {loi}" + "\n")
    tep_sai_duoi.unlink()

    # Loi 3: File rong (0 byte)
    tep_rong = Path("data/tam_rong.csv")
    tep_rong.write_text("", encoding = "utf-8")
    try:
        kiem_tra_tep_csv(tep_rong)
    except LoiNapDuLieu as loi:
        print(f"Loi file rong -> {loi}" + "\n")
    tep_rong.unlink()

    # Loi 4: Thieu cot bat buoc
    tep_thieu_cot = Path("data/tam_thieu_cot.csv")
    tep_thieu_cot.write_text("order_id,customer_id\n1,2\n", encoding = "utf-8")
    try:
        NguonOrder(tep_thieu_cot).nap()
    except LoiNapDuLieu as loi:
        print(f"Loi thieu cot bat buoc -> {loi}")
    tep_thieu_cot.unlink()
