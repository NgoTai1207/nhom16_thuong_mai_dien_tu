from pathlib import Path
import pandas as pd

try:
    from . import cau_hinh
except ImportError:
    import cau_hinh
    
try:
    from lop_co_so import NguonDuLieu
except ImportError:
    from olist.lop_co_so import NguonDuLieu

class LoiNapDuLieu(Exception):
    """Ngoai le tu dinh nghia cho cac loi trong qua trinh nap du lieu."""
    pass

def kiem_tra_tep_csv(duong_dan: Path | str) -> None:
    """Kiem tra tep ton tai, dung dinh dang CSV va khong bi rong.

    Tham so:
        duong_dan: Duong dan toi tep CSV can kiem tra.

    Tra ve:
        Khong co

    Ngoai le:
        LoiNapDuLieu neu tep khong ton tai, sai duoi .csv hoac rong 0 byte.
    """
    p = Path(duong_dan)
    if not p.exists():                                                      # Kiem tra ton tai tep
        raise LoiNapDuLieu(f"Khong tim thay tep tai '{p}'.")
    if p.suffix.lower() != ".csv":                                          # Kiem tra dung duoi .csv
        raise LoiNapDuLieu(f"Tep '{p.name}' sai dinh dang (yeu cau .csv).")
    if p.stat().st_size == 0:                                               # Kiem tra tep 0 byte hay la tep rong
        raise LoiNapDuLieu(f"Tep '{p.name}' rong.")

def doc_csv_tho(duong_dan: Path | str) -> pd.DataFrame:
    """Doc du lieu CSV tho, kiem tra loi dinh dang va bang rong.

    Tham so:
        duong_dan: Duong dan toi tep CSV can doc.
    
    Tra ve: 
        Bang du lieu pd.DataFrame doc duoc tu tep CSV.
   
    Ngoai le: 
        LoiNapDuLieu neu tep khong hop le, loi cu phap CSV hoac bang rong.
    """
    p = Path(duong_dan)
    kiem_tra_tep_csv(p)
    try:
        df = pd.read_csv(p, encoding = "utf-8-sig", skip_blank_lines = False)
    except Exception as loi:
        raise LoiNapDuLieu(f"Loi dinh dang khi doc tep '{p.name}': {loi}")

    if df.empty:                                                            # Kiem tra DataFrame rong
        raise LoiNapDuLieu(f"Du lieu trong tep '{p.name}' bi rong.")
    return df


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
        cau_hinh: Cau hinh cua do an
    """
    cau_hinh = None
    COT_ORDERS = None
    COT_ORDERS_ANH_VIET = None # Tu dien dinh nghia ten cot chuan tieng Viet cho bang orders

    @classmethod
    def cai_dat_cau_hinh(cls, cau_hinh: dict) -> None:
        """Cap nhat cau hinh chung cua lop NguonOrder
        
        Tham so:
            cau_hinh: Cau hinh cua do an

        Tra ve:
            Khong co

        Ngoai le:
            Khong co
        """
        cls.cau_hinh = cau_hinh
        cls.COT_ORDERS = cau_hinh["cac_cot_orders"]
        cls.COT_ORDERS_ANH_VIET = {
            "order_id": cls.COT_ORDERS[0],
            "customer_id": cls.COT_ORDERS[1],
            "order_status": cls.COT_ORDERS[2],
            "order_purchase_timestamp": cls.COT_ORDERS[3],
            "order_approved_at": cls.COT_ORDERS[4],
            "order_delivered_carrier_date": cls.COT_ORDERS[5],
            "order_delivered_customer_date": cls.COT_ORDERS[6],
            "order_estimated_delivery_date": cls.COT_ORDERS[7],
        }

    def __init__(self, duong_dan: Path | str) -> None:
        """Khoi tao doi tuong nguon du lieu cho bang orders.

        Tham so:
            duong_dan: Duong dan toi tep olist_orders_dataset.csv.

        Tra ve:
            Khong co.

        Ngoai le: 
            Khong co.
        """
        super().__init__(duong_dan, ten_bang = "orders")

    def nap(self) -> pd.DataFrame:
        """Nap du lieu bang orders va doi ten cot sang tieng Viet.

        Tham so: 
            Khong co.
        
        Tra ve: 
            Bang pd.DataFrame cua orders da chuan hoa ten cot tieng Viet.
        
        Ngoai le: 
            LoiNapDuLieu neu tep khong hop le hoac thieu cot bat buoc.
        """
        df_tho = doc_csv_tho(self.duong_dan)                                # Doc tep CSV tho
        self.dataframe = xu_ly_ten_cot(df_tho, NguonOrder.COT_ORDERS_ANH_VIET)                  # Kiem tra va doi ten cot
        return self.dataframe


class NguonOrderItem(NguonDuLieu):
    """Lop nap du lieu tu bang chi tiet don hang order_items.

    Thuoc tinh:
        ten_bang: Ten bang du lieu duoc gan co dinh la 'order_items'.
        duong_dan: Duong dan toi tep CSV chi tiet don hang.
        dataframe: Bang du lieu pd.DataFrame sau khi nap va chuan hoa cot.
    """
    cau_hinh = None
    COT_ITEMS = None
    COT_ITEMS_ANH_VIET = None # Tu dien dinh nghia ten cot chuan tieng Viet cho bang orders_items
    
    @classmethod
    def cai_dat_cau_hinh(cls, cau_hinh: dict) -> None:
        """Cap nhat cau hinh chung cua lop NguonOrderItem
        
        Tham so:
            cau_hinh: Cau hinh cua do an

        Tra ve:
            Khong co

        Ngoai le:
            Khong co
        """
        cls.cau_hinh = cau_hinh
        cls.COT_ITEMS = cau_hinh["cac_cot_items"]
        cls.COT_ITEMS_ANH_VIET = {                             
            "order_id": cls.COT_ITEMS[0],
            "order_item_id": cls.COT_ITEMS[1],
            "product_id": cls.COT_ITEMS[2],
            "seller_id": cls.COT_ITEMS[3],
            "shipping_limit_date": cls.COT_ITEMS[4],
            "price": cls.COT_ITEMS[5],
            "freight_value": cls.COT_ITEMS[6],
        }

    def __init__(self, duong_dan: Path | str) -> None:
        """Khoi tao doi tuong nguon du lieu cho bang order_items.

        Tham so:
            duong_dan: Duong dan toi tep olist_order_items_dataset.csv.

        Tra ve:
            Khong co.
        
        Ngoai le: 
            Khong co.
        """
        super().__init__(duong_dan, ten_bang = "order_items")

    def nap(self) -> pd.DataFrame:
        """Nap du lieu bang order_items va doi ten cot sang tieng Viet.

        Tham so: Khong co.
        Tra ve: Bang pd.DataFrame cua order_items da chuan hoa ten cot tieng Viet.
        Ngoai le: LoiNapDuLieu neu tep khong hop le hoac thieu cot bat buoc.
        """
        df_tho = doc_csv_tho(self.duong_dan)                                # Doc tep CSV tho
        self.dataframe = xu_ly_ten_cot(df_tho, NguonOrderItem.COT_ITEMS_ANH_VIET)             # Kiem tra va doi ten cot
        return self.dataframe


class NguonHoliday(NguonDuLieu):
    """Lop nap du lieu tu bang ngay le holidays.

    Thuoc tinh:
        ten_bang: Ten bang du lieu duoc gan co dinh la 'holidays'.
        duong_dan: Duong dan toi tep CSV ngay le.
        dataframe: Bang du lieu pd.DataFrame sau khi nap va doi ten cot.
    """
    cau_hinh = None
    COT_HOLIDAYS = None
    COT_HOLIDAYS_ANH_VIET = None # Tu dien dinh nghia ten cot chuan tieng Viet cho bang holidays

    @classmethod
    def cai_dat_cau_hinh(cls, cau_hinh: dict) -> None:
        """Cap nhat cau hinh chung cua lop NguonHoliday
        
        Tham so:
            cau_hinh: Cau hinh cua do an

        Tra ve:
            Khong co

        Ngoai le:
            Khong co
        """
        cls.cau_hinh = cau_hinh
        cls.COT_HOLIDAYS = cau_hinh["cac_cot_holidays"]
        cls.COT_HOLIDAYS_ANH_VIET = {                                
            "date": cls.COT_HOLIDAYS[0],
            "unnamed: 1_level_1": cls.COT_HOLIDAYS[1],
            "name": cls.COT_HOLIDAYS[2],
            "type": cls.COT_HOLIDAYS[3],
        }

    def __init__(self, duong_dan: Path | str) -> None:
        """Khoi tao doi tuong nguon du lieu cho bang holidays.

        Tham so:
            duong_dan: Duong dan toi tep brazil_holiday_2017.csv.
        
        Tra ve:
            Khong co.
        
        Ngoai le:
            Khong co.
        """
        super().__init__(duong_dan, ten_bang = "holidays")

    def nap(self) -> pd.DataFrame:
        """Nap du lieu bang holidays va doi ten cot sang tieng Viet.

        Tham so: Khong co.
        Tra ve: Bang pd.DataFrame cua holidays da chuan hoa ten cot.
        Ngoai le: LoiNapDuLieu neu tep khong hop le hoac thieu cot bat buoc.
        """
        df_tho = doc_csv_tho(self.duong_dan)                                # Doc CSV tho
        self.dataframe = xu_ly_ten_cot(df_tho, NguonHoliday.COT_HOLIDAYS_ANH_VIET)                # Kiem tra va doi ten cot sang tieng Viet
        return self.dataframe

def chon_lop_nguon(duong_dan: Path | str) -> type[NguonDuLieu]:
    """Doi chieu ten tep du lieu de chon dung lop nguon tuong ung.

    Tham so:
        duong_dan: Duong dan toi tep du lieu can xac dinh lop xu ly.
    
    Tra ve:
        Lop con ke thua NguonDuLieu tuong ung voi ten tep dau vao.
    
    Ngoai le:
        LoiNapDuLieu neu ten tep khong khop voi bat ky nguon du lieu nao.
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
    
    Tra ve:
        Bang pd.DataFrame da duoc nap va chuan hoa ten cot tieng Viet.
    
    Ngoai le: 
        LoiNapDuLieu neu qua trinh nhan dien hoac nap du lieu gap loi.
    """
    lop_nguon = chon_lop_nguon(duong_dan)                                   # Xac dinh class tuong ung voi ten tep
    doi_tuong = lop_nguon(duong_dan)                                        # Khoi tao doi tuong tu class da chon
    return doi_tuong.nap()                                            # Goi phuong thuc nap() cua doi tuong


# Chay thu
if __name__ == "__main__":
    print("1. KIEM THU TRUONG HOP BINH THUONG")                         # Kiem tra cac truong hop binh thuong khong loi
    cau_hinh_chung = cau_hinh.doc_cau_hinh("cau_hinh.yaml")
    NguonOrder.cai_dat_cau_hinh(cau_hinh_chung)
    NguonOrderItem.cai_dat_cau_hinh(cau_hinh_chung)
    NguonHoliday.cai_dat_cau_hinh(cau_hinh_chung)
    # Kiem thu @classmethod tao_va_nap() va __repr__() tren 3 lop con
    nguon_orders = NguonOrder.tao_va_nap(cau_hinh_chung["duong_dan"]["data_orders"])           # Khoi tao va nap nhanh bang nguon_orders
    print(f"{repr(nguon_orders)}")
    print(f"Cot orders: {list(nguon_orders.dataframe.columns)}" + "\n")  

    nguon_items = NguonOrderItem.tao_va_nap(cau_hinh_chung["duong_dan"]["data_items"])         # Khoi tao va nap nhanh bang nguon_items
    print(f"{repr(nguon_items)}")
    print(f"Cot order_items: {list(nguon_items.dataframe.columns)}" + "\n")

    nguon_holidays = NguonHoliday.tao_va_nap(cau_hinh_chung["duong_dan"]["data_holidays"])     # Khoi tao va nap nhanh bang holidays
    print(f"{repr(nguon_holidays)}")
    print(f"Cot holidays: {list(nguon_holidays.dataframe.columns)}" + "\n")
    
    # Kiem thu ham dieu phoi nap_du_lieu() tren ca 3 bang
    for duong_dan in cau_hinh_chung["duong_dan"].values():         # Duyet qua 3 duong dan du lieu mau
        df_nap = nap_du_lieu(duong_dan)                            # Nap du lieu thong qua ham dieu phoi
        print(f"Ham nap_du_lieu('{duong_dan}') gom {len(df_nap)} dong. \n3 dong dau:")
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
