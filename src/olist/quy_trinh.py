import pandas as pd
import time
import json
import pyarrow
from pathlib import Path
import logging
try:
    from olist import nap, lam_sach_du_lieu, ket_hop, phan_tich, bieu_do, cau_hinh
except ImportError:
    import nap, lam_sach_du_lieu, ket_hop, phan_tich, bieu_do, cau_hinh

def tao_logger(duong_dan: str|Path) -> logging:
    """Tao logger de ghi file log
    
    Tham so:
        duong_dan: Noi luu file log

    Tra ve:
        Logging de ghi log
    """
    p = Path(duong_dan)
    p.parent.mkdir(parents= True, exist_ok= True)

    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        handler = logging.FileHandler(p, encoding= 'utf-8', mode = 'w')
        formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


class LoiQuyTrinh(Exception):
    """Ngoai le phat sinh trong luc dieu phoi chuong trinh"""

class QuyTrinhPhanTich:
    """Lop chiu trach nhiem dieu phoi hoat dong cua toan bo chuong trinh"""
    def __init__(self, cau_hinh: dict):
        self.cau_hinh = cau_hinh
        self.ghi_log = tao_logger(cau_hinh["thu_muc_log"])

        nap.NguonOrder.cai_dat_cau_hinh(cau_hinh)
        nap.NguonOrderItem.cai_dat_cau_hinh(cau_hinh)
        nap.NguonHoliday.cai_dat_cau_hinh(cau_hinh)
        lam_sach_du_lieu.BoLamSach.cai_dat_cau_hinh(cau_hinh)
        ket_hop.BoKetHop.cai_dat_cau_hinh(cau_hinh)
        phan_tich.BoPhanTich.cai_dat_cau_hinh(cau_hinh)
        bieu_do.BoBieuDo.cai_dat_cau_hinh(cau_hinh)

        self.orders = None
        self.items = None
        self.holidays = None

        self.bo_lam_sach = lam_sach_du_lieu.BoLamSach(cau_hinh["nam_phan_tich"])
        self.bo_ket_hop = None
        self.bo_phan_tich = None
        self.bo_bieu_do = None

        self.trang_thai = {
            cau_hinh["trang_thai_chuong_trinh"][0]: False,
            cau_hinh["trang_thai_chuong_trinh"][1]: False,
            cau_hinh["trang_thai_chuong_trinh"][2]: False,
            cau_hinh["trang_thai_chuong_trinh"][3]: False,
            cau_hinh["trang_thai_chuong_trinh"][4]: False
        }

        self.duong_dan = {}

        self.bat_dau = 0
        self.ket_thuc = 0

        self.ket_qua_phan_tich = None
        self.thong_ke = None
        self.ket_qua = {
            "nhom": "16", 
            "thanh_vien": ["25280072", "25280059", "25280062", "25280066"], 
            "cau_hoi": ("So luong don hang va doanh thu trung binh moi ngay le cao"
                        "hay thap hon bao nhieu phan tram so voi ngay thuong tren san Olist "
                        "nam 2017"),
            "nguon_du_lieu": [],
            "so_dong_tho": {},
            "so_dong_sach": {},
            "thong_ke_lam_sach": {},
            "ket_qua": {},
            "hinh": None,
            "bang": None,
            "seed": None,
            "phien_ban_python": "3.11.4",
            "thoi_gian_chay_giay": 0
        }

    def kiem_tra_buoc_truoc(self, buoc: str):
        """Kiem tra cac buoc phia truoc da duoc thuc hien hay chua
        
        Tham so:
            buoc: Buoc ma ta muon kiem tra cac buoc o truoc

        Tra ve:
            Khong co

        Ngoai le:
            Buoc ngay truoc chua duoc thuc hien
        """
        if buoc == self.cau_hinh["trang_thai_chuong_trinh"][0]:
            return
        cac_buoc_truoc = {
            self.cau_hinh["trang_thai_chuong_trinh"][1]: self.cau_hinh["trang_thai_chuong_trinh"][0],
            self.cau_hinh["trang_thai_chuong_trinh"][2]: self.cau_hinh["trang_thai_chuong_trinh"][1],
            self.cau_hinh["trang_thai_chuong_trinh"][3]: self.cau_hinh["trang_thai_chuong_trinh"][2],
            self.cau_hinh["trang_thai_chuong_trinh"][4]: self.cau_hinh["trang_thai_chuong_trinh"][3],
        }
        buoc_truoc = cac_buoc_truoc[buoc]
        if self.trang_thai[buoc_truoc] is False:
            loi = f"Khong the thuc hien: {buoc}, do chua thuc hien: {buoc_truoc}"
            self.ghi_log.error(loi)
            raise LoiQuyTrinh(loi)
        self.ghi_log.info(f"Kiem tra cac buoc truoc {buoc} thanh cong")

    def danh_dau(self, buoc: str):
        """Danh dau trang thai cua buoc
        
        Tham so:
            buoc: Buoc muon danh dau

        Tra ve:
            Khong co

        Ngoai le:
            Khong co
        """
        self.trang_thai[buoc] = True

    def reset_trang_thai(self, buoc: str):
        """Cap nhat trang thai cua cac buoc chua duoc thuc hien
        
        Tham so:
            buoc: Buoc ma t muon cap nhat trang thai cua cac buoc phia sau

        Tra ve:
            Khong co

        Ngoai le:
            Khong co
        """
        if buoc == self.cau_hinh["trang_thai_chuong_trinh"][4]:
            return
        cac_buoc_sau = {
            self.cau_hinh["trang_thai_chuong_trinh"][0]: self.cau_hinh["trang_thai_chuong_trinh"][1:5],
            self.cau_hinh["trang_thai_chuong_trinh"][1]: self.cau_hinh["trang_thai_chuong_trinh"][2:5],
            self.cau_hinh["trang_thai_chuong_trinh"][2]: self.cau_hinh["trang_thai_chuong_trinh"][3:5],
            self.cau_hinh["trang_thai_chuong_trinh"][3]: self.cau_hinh["trang_thai_chuong_trinh"][4],
        }
        for buoc_sau in cac_buoc_sau[buoc]:
            self.trang_thai[buoc_sau] = False

    def chay_nap(self, duong_dan_1: str|Path, duong_dan_2: str|Path, 
                 duong_dan_3: str|Path) -> list[pd.DataFrame]:
        """Chay buoc nap du lieu
        
        Tham so:
            duong_dan_1: Duong dan toi noi luu du lieu orders
            duong_dan_2: Duong dan toi noi luu du lieu items
            duong_dan_3: Duong dan toi noi luu du lieu holidays

        Tra ve:
            List ba DataFrame cua ba bang du lieu duoc nap

        Ngoai le:
            Thieu duong dan de thuc hien nap du lieu
        """
        self.ghi_log.info("="*10 + "Bat dau chuong trinh" + "="*10)
        if duong_dan_1 == '' or duong_dan_2 == '' or duong_dan_3 == '':
            self.ghi_log.error("Khong the nap du lieu do thieu duong dan")
            raise LoiQuyTrinh("Thieu duong dan de thuc hien nap du lieu")
        elif duong_dan_1 is None or duong_dan_2 is None or duong_dan_3 is None:
            self.ghi_log.error("Khong the nap du lieu do thieu duong dan")
            raise LoiQuyTrinh("Thieu duong dan de thuc hien nap du lieu")
        
        self.kiem_tra_buoc_truoc(self.cau_hinh["trang_thai_chuong_trinh"][0])
        self.reset_trang_thai(self.cau_hinh["trang_thai_chuong_trinh"][0])
        self.ghi_log.info("-"*5 + "Bat dau qua trinh nap du lieu" + "-"*5)

        self.orders = nap.NguonOrder.tao_va_nap(duong_dan_1)
        self.ghi_log.info(f"Nap thanh cong: {repr(self.orders)}")
        self.items = nap.NguonOrderItem.tao_va_nap(duong_dan_2)
        self.ghi_log.info(f"Nap thanh cong: {repr(self.items)}")
        self.holidays = nap.NguonHoliday.tao_va_nap(duong_dan_3)
        self.ghi_log.info(f"Nap thanh cong: {repr(self.holidays)}")

        self.orders.dataframe.to_parquet(self.cau_hinh["interim"]["raw_orders"], index = False)
        self.items.dataframe.to_parquet(self.cau_hinh["interim"]["raw_items"], index = False)
        self.holidays.dataframe.to_parquet(self.cau_hinh["interim"]["raw_holidays"], index = False)
        
        self.danh_dau(self.cau_hinh["trang_thai_chuong_trinh"][0])
        self.ghi_log.info("Nap du lieu thanh cong")
        return [self.orders.dataframe, self.items.dataframe, self.holidays.dataframe]

    def chay_lam_sach(self, orders: pd.DataFrame = None, items: pd.DataFrame = None, 
                      holidays: pd.DataFrame = None) ->  list[pd.DataFrame]:
        """Chay buoc lam sach du lieu
        
        Tham so:
            orders: Bang du lieu orders tu buoc nap
            items: Bang du lieu items tu buoc nap
            holidays: Bang du lieu holidays tu buoc nap
            
        Tra ve:
            List ba DataFrame da duoc lam sach

        Ngoai le:
            Chua thuc hien buoc nap
        """
        self.ghi_log.info("-"*5 + "Bat dau qua trinh lam sach du lieu" + "-"*5)
        self.kiem_tra_buoc_truoc(self.cau_hinh["trang_thai_chuong_trinh"][1])
        self.reset_trang_thai(self.cau_hinh["trang_thai_chuong_trinh"][1])

        if orders is None:
            orders = pd.read_parquet(self.cau_hinh["interim"]["raw_orders"])
            items = pd.read_parquet(self.cau_hinh["interim"]["raw_items"])
            holidays = pd.read_parquet(self.cau_hinh["interim"]["raw_holidays"])

        orders_sach = self.bo_lam_sach.lam_sach(orders)
        self.ghi_log.info(f"Lam sach thanh cong, du lieu orders_sach co {orders_sach.shape[0]} dong va {orders_sach.shape[1]} cot")
        items_sach = self.bo_lam_sach.lam_sach(items)
        self.ghi_log.info(f"Lam sach thanh cong, du lieu items_sach co {items_sach.shape[0]} dong va {items_sach.shape[1]} cot")
        holidays_sach = self.bo_lam_sach.lam_sach(holidays)
        self.ghi_log.info(f"Lam sach thanh cong, du lieu holidays_sach co {holidays_sach.shape[0]} dong va {holidays_sach.shape[1]} cot")

        orders_sach.to_parquet(self.cau_hinh["interim"]["clean_orders"], index = False)
        items_sach.to_parquet(self.cau_hinh["interim"]["clean_items"], index = False)
        holidays_sach.to_parquet(self.cau_hinh["interim"]["clean_holidays"], index = False)
        self.thong_ke = {"orders": lam_sach_du_lieu.thong_ke_lam_sach(self.orders.dataframe, orders_sach),
                         "items": lam_sach_du_lieu.thong_ke_lam_sach(self.items.dataframe, items_sach),
                         "holidays": lam_sach_du_lieu.thong_ke_lam_sach(self.holidays.dataframe, holidays_sach)
                         }
        
        self.danh_dau(self.cau_hinh["trang_thai_chuong_trinh"][1])
        self.ghi_log.info("Lam sach du lieu thanh cong")
        return orders_sach, items_sach, holidays_sach

    def chay_ket_hop(self, orders_sach: pd.DataFrame = None, items_sach: pd.DataFrame = None, 
                     holidays_sach: pd.DataFrame = None) -> pd.DataFrame:
        """Chay buoc ket hop du lieu
        
        Tham so:
            orders_sach: Bang du lieu orders sau khi duoc lam sach
            items_sach: Bang du lieu items sau khi duoc lam sach
            holidays_sach: Bang du lieu holidays sau khi duoc lam sach
            
        Tra ve:
            DataFrame gop tu ba bang du lieu va bo bot cot khong can thiet

        Ngoai le:
            Chua thuc hien buoc lam_sach
        """
        self.ghi_log.info("-"*5 + "Bat dau qua trinh ket hop du lieu" + "-"*5)
        self.kiem_tra_buoc_truoc(self.cau_hinh["trang_thai_chuong_trinh"][2])
        self.reset_trang_thai(self.cau_hinh["trang_thai_chuong_trinh"][2])

        if orders_sach is None:
            orders_sach = pd.read_parquet(self.cau_hinh["interim"]["clean_orders"])
            items_sach = pd.read_parquet(self.cau_hinh["interim"]["clean_items"])
            holidays_sach = pd.read_parquet(self.cau_hinh["interim"]["clean_holidays"])

        self.bo_ket_hop = ket_hop.BoKetHop(orders_sach, items_sach, holidays_sach)
        bang_ket_hop = self.bo_ket_hop.gop_bang()
        self.ghi_log.info(f"Ket hop thanh cong, du lieu sau ket hop co {bang_ket_hop.shape[0]} dong va {bang_ket_hop.shape[1]} cot")

        bang_ket_hop.to_parquet(self.cau_hinh["interim"]["merged_data"], index = False)
        bang_ket_hop.to_csv(self.cau_hinh["processed"], index = False)

        self.danh_dau(self.cau_hinh["trang_thai_chuong_trinh"][2])
        self.ghi_log.info("Ket hop du lieu thanh cong")
        return bang_ket_hop

    def chay_phan_tich(self, du_lieu_ket_hop: pd.DataFrame = None) -> dict:
        """Chay buoc phan tich du lieu
        
        Tham so:
            du_lieu_ket_hop: DataFrame duoc gop tu ba bang du lieu
            
        Tra ve:
            Dict gom ket qua cua cac cau hoi phan tich duoc thuc hien

        Ngoai le:
            Chua thuc hien buoc ket_hop
        """
        self.ghi_log.info("-"*5 + "Bat dau qua trinh phan tich du lieu" + "-"*5)
        self.kiem_tra_buoc_truoc(self.cau_hinh["trang_thai_chuong_trinh"][3])
        self.reset_trang_thai(self.cau_hinh["trang_thai_chuong_trinh"][3])

        if du_lieu_ket_hop is None:
            du_lieu_ket_hop = pd.read_parquet(self.cau_hinh["interim"]["merged_data"])
        self.bo_phan_tich = phan_tich.BoPhanTich(du_lieu_ket_hop)
        self.ket_qua_phan_tich = self.bo_phan_tich.tra_loi_cau_hoi()

        self.danh_dau(self.cau_hinh["trang_thai_chuong_trinh"][3])
        self.ghi_log.info("Phan tich du lieu thanh cong")
        return self.ket_qua_phan_tich

    def chay_bieu_do(self, du_lieu_ket_hop: pd.DataFrame = None) -> dict[list[Path]]:
        """Chay buoc ve bieu do
        
        Tham so:
            du_lieu_ket_hop: DataFrame duoc gop tu ba bang du lieu
            
        Tra ve:
            Dict gom list duong dan toi hinh ve bieu do va bang du lieu

        Ngoai le:
            Chua thuc hien buoc phan_tich
        """
        self.ghi_log.info("-"*5 + "Bat dau qua trinh ve bieu do" + "-"*5)
        self.kiem_tra_buoc_truoc(self.cau_hinh["trang_thai_chuong_trinh"][4])
        self.reset_trang_thai(self.cau_hinh["trang_thai_chuong_trinh"][4])

        if du_lieu_ket_hop is None:
            du_lieu_ket_hop = pd.read_parquet(self.cau_hinh["interim"]["merged_data"])
        self.bo_bieu_do = bieu_do.BoBieuDo(du_lieu_ket_hop)
        cac_duong_dan = self.bo_bieu_do.ve_bieu_do_phan_tich(self.cau_hinh["thu_muc_ra"])
        self.duong_dan["hinh"] = cac_duong_dan[0:4]
        self.duong_dan["bang"] = cac_duong_dan[4:]

        self.danh_dau(self.cau_hinh["trang_thai_chuong_trinh"][4])
        self.ghi_log.info(f"Ve bieu do thanh cong: {self.duong_dan['hinh']}")
        self.ghi_log.info(f"Tao bang du lieu thanh cong: {self.duong_dan['bang']}")
        return self.duong_dan

    def chay_tat_ca(self, duong_dan_1: str|Path, duong_dan_2: str|Path, 
                 duong_dan_3: str|Path) -> dict:
        """Chay toan bo chuong trinh
        
        Tham so:
            duong_dan_1: Duong dan toi noi luu du lieu orders
            duong_dan_2: Duong dan toi noi luu du lieu items
            duong_dan_3: Duong dan toi noi luu du lieu holidays

        Tra ve:
            Duong dan toi noi luu ket qua cua chuong trinh

        Ngoai le:
            Thieu duong dan de thuc hien nap du lieu
        """
        self.bat_dau = time.perf_counter()
        if duong_dan_1 == '' or duong_dan_2 == '' or duong_dan_3 == '':
            loi = "Thieu duong dan de thuc hien nap du lieu"
            self.ghi_log.error(loi)
            raise LoiQuyTrinh(loi)
        elif duong_dan_1 is None or duong_dan_2 is None or duong_dan_3 is None:
            loi = "Thieu duong dan de thuc hien nap du lieu"
            self.ghi_log.error(loi)
            raise LoiQuyTrinh(loi)
        orders, items, holidays = self.chay_nap(duong_dan_1, duong_dan_2, duong_dan_3)
        orders_sach, items_sach, holidays_sach = self.chay_lam_sach(orders, items, holidays)
        du_lieu_ket_hop = self.chay_ket_hop(orders_sach, items_sach, holidays_sach)
        self.chay_phan_tich(du_lieu_ket_hop)
        self.chay_bieu_do(du_lieu_ket_hop)
        self.ket_thuc = time.perf_counter()
        duong_dan_ket_qua = self.xuat_ket_qua(orders_sach, items_sach, holidays_sach, self.cau_hinh["thu_muc_ra"])
        self.ghi_log.info("="*10 + "Ket thuc chuong trinh" + "="*10)
        return duong_dan_ket_qua

    def xuat_ket_qua(self, orders_sach: pd.DataFrame, items_sach: pd.DataFrame, holidays_sach: pd.DataFrame, thu_muc_ra: str|Path) -> Path:
        """Xuat ket qua cua qua trinh phan tich thanh .json
        
        Tham so:
            orders_sach: Bang du lieu orders sau khi duoc lam sach
            items_sach: Bang du lieu items sau khi duoc lam sach
            holidays_sach: Bang du lieu holidays sau khi duoc lam sach
            thu_muc_ra: Noi luu ket qua

        Tra ve:
            Duong dan toi noi luu file .json
        """
        self.ket_qua["nguon_du_lieu"].append({"ten": self.orders.ten_bang, "loai": self.orders.duong_dan.suffix, "duong_dan": self.orders.duong_dan})
        self.ket_qua["nguon_du_lieu"].append({"ten": self.items.ten_bang, "loai": self.items.duong_dan.suffix, "duong_dan": self.items.duong_dan})
        self.ket_qua["nguon_du_lieu"].append({"ten": self.holidays.ten_bang, "loai": self.holidays.duong_dan.suffix, "duong_dan": self.holidays.duong_dan})

        self.ket_qua["so_dong_tho"]["orders"] = self.orders.dataframe.shape[0]
        self.ket_qua["so_dong_tho"]["items"] = self.items.dataframe.shape[0]
        self.ket_qua["so_dong_tho"]["holidays"] = self.holidays.dataframe.shape[0]

        self.ket_qua["so_dong_sach"]["orders"] = orders_sach.shape[0]
        self.ket_qua["so_dong_sach"]["items"] = items_sach.shape[0]
        self.ket_qua["so_dong_sach"]["holidays"] = holidays_sach.shape[0]

        self.ket_qua["thong_ke_lam_sach"] = self.thong_ke

        self.ket_qua["ket_qua"]["tong_don_hang"] = self.ket_qua_phan_tich["cau_1"]["tong_don_hang"]
        self.ket_qua["ket_qua"]["tong_doanh_thu"] = self.ket_qua_phan_tich["cau_1"]["tong_doanh_thu"]
        self.ket_qua["ket_qua"]["so_ngay"] = self.ket_qua_phan_tich["cau_1"]["so_ngay"]
        self.ket_qua["ket_qua"]["so_don_hang_trung_binh_ngay"] = self.ket_qua_phan_tich["cau_1"]["don_trung_binh_ngay"]
        self.ket_qua["ket_qua"]["doanh_thu_trung_binh_ngay"] = self.ket_qua_phan_tich["cau_1"]["doanh_thu_trung_binh_ngay"]
        self.ket_qua["ket_qua"]["bang_don_hang_trung_binh_ngay_le_va_ngay_thuong"] = self.ket_qua_phan_tich["cau_2"]
        self.ket_qua["ket_qua"]["bang_doanh_thu_trung_binh_ngay_le_va_ngay_thuong"] = self.ket_qua_phan_tich["cau_3"]
        if self.ket_qua_phan_tich["cau_4"]["chenh_lech_don_phan_tram"] <= 0:
            self.ket_qua["ket_qua"]["So_don_hang_ngay_le_thap_hon_ngay_thuong_(phan_tram)"] = abs(self.ket_qua_phan_tich["cau_4"]["chenh_lech_don_phan_tram"])
        else:
            self.ket_qua["ket_qua"]["So_don_hang_ngay_le_cao_hon_ngay_thuong_(phan_tram)"] = self.ket_qua_phan_tich["cau_4"]["chenh_lech_don_phan_tram"]
        if self.ket_qua_phan_tich["cau_4"]["chenh_lech_don_phan_tram"] <= 0:
            self.ket_qua["ket_qua"]["Doanh_thu_ngay_le_thap_hon_ngay_thuong_(phan_tram)"] = abs(self.ket_qua_phan_tich["cau_4"]["chenh_lech_doanh_thu_phan_tram"])
        else:
            self.ket_qua["ket_qua"]["Doanh_thu_ngay_le_cao_hon_ngay_thuong_(phan_tram)"] = self.ket_qua_phan_tich["cau_4"]["chenh_lech_doanh_thu_phan_tram"]

        self.ket_qua["hinh"] = self.duong_dan["hinh"]
        self.ket_qua["bang"] = self.duong_dan["bang"]

        if self.ket_thuc != 0 and self.bat_dau != 0:
            self.ket_qua["thoi_gian_chay_giay"] = round(self.ket_thuc - self.bat_dau, 2)

        p = Path(thu_muc_ra)
        duong_dan = p/"tom_tat.json"
        p.mkdir(parents = True, exist_ok = True)
        with open(duong_dan, 'w', encoding="utf_8") as f:
            json.dump(self.ket_qua, f, ensure_ascii = False, indent = 4, default = str)
        return Path(duong_dan)

if __name__ == "__main__":
    cau_hinh_chung = cau_hinh.doc_cau_hinh("cau_hinh.yaml")
    quy_trinh = QuyTrinhPhanTich(cau_hinh_chung)
    quy_trinh.chay_tat_ca(*cau_hinh_chung["duong_dan"].values())
    for i in quy_trinh.ket_qua_phan_tich.items():
        print(i)