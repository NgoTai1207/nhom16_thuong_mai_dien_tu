import pandas as pd
from pathlib import Path
import nap, lam_sach_du_lieu, ket_hop, phan_tich, bieu_do, cau_hinh

class LoiQuyTrinh(Exception):
    """Ngoai le phat sinh trong luc dieu phoi chuong trinh"""

class QuyTrinhPhanTich:
    """Lop chiu trach nhiem dieu phoi hoat dong cua toan bo chuong trinh"""
    def __init__(self, cau_hinh: dict):
        self.cau_hinh = cau_hinh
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

        self.ket_qua = None
        self.duong_dan = []

        self.trang_thai = {
            cau_hinh["trang_thai_chuong_trinh"][0]: False,
            cau_hinh["trang_thai_chuong_trinh"][1]: False,
            cau_hinh["trang_thai_chuong_trinh"][2]: False,
            cau_hinh["trang_thai_chuong_trinh"][3]: False,
            cau_hinh["trang_thai_chuong_trinh"][4]: False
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
            raise LoiQuyTrinh(f"Khong the thuc hien: {buoc}, do chua thuc hien: {buoc_truoc}")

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
        if duong_dan_1 == '' or duong_dan_2 == '' or duong_dan_3 == '':
            raise LoiQuyTrinh("Thieu duong dan de thuc hien nap du lieu")
        elif duong_dan_1 is None or duong_dan_2 is None or duong_dan_3 is None:
            raise LoiQuyTrinh("Thieu duong dan de thuc hien nap du lieu")
        
        self.kiem_tra_buoc_truoc(self.cau_hinh["trang_thai_chuong_trinh"][0])
        self.reset_trang_thai(self.cau_hinh["trang_thai_chuong_trinh"][0])

        self.orders = nap.nap_du_lieu(duong_dan_1)
        self.items = nap.nap_du_lieu(duong_dan_2)
        self.holidays = nap.nap_du_lieu(duong_dan_3)

        self.orders.to_parquet(self.cau_hinh["interim"]["raw_orders"], index = False)
        self.items.to_parquet(self.cau_hinh["interim"]["raw_items"], index = False)
        self.holidays.to_parquet(self.cau_hinh["interim"]["raw_holidays"], index = False)
        
        self.danh_dau(self.cau_hinh["trang_thai_chuong_trinh"][0])
        return [self.orders, self.items, self.holidays]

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
        self.kiem_tra_buoc_truoc(self.cau_hinh["trang_thai_chuong_trinh"][1])
        self.reset_trang_thai(self.cau_hinh["trang_thai_chuong_trinh"][1])
        if orders is None:
            orders = pd.read_parquet(self.cau_hinh["interim"]["raw_orders"])
            items = pd.read_parquet(self.cau_hinh["interim"]["raw_items"])
            holidays = pd.read_parquet(self.cau_hinh["interim"]["raw_holidays"])

        orders_sach = self.bo_lam_sach.lam_sach(orders)
        items_sach = self.bo_lam_sach.lam_sach(items)
        holidays_sach = self.bo_lam_sach.lam_sach(holidays)

        orders_sach.to_parquet(self.cau_hinh["interim"]["clean_orders"], index = False)
        items_sach.to_parquet(self.cau_hinh["interim"]["clean_items"], index = False)
        holidays_sach.to_parquet(self.cau_hinh["interim"]["clean_holidays"], index = False)
        self.danh_dau(self.cau_hinh["trang_thai_chuong_trinh"][1])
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
        self.kiem_tra_buoc_truoc(self.cau_hinh["trang_thai_chuong_trinh"][2])
        self.reset_trang_thai(self.cau_hinh["trang_thai_chuong_trinh"][2])

        if orders_sach is None:
            orders_sach = pd.read_parquet(self.cau_hinh["interim"]["clean_orders"])
            items_sach = pd.read_parquet(self.cau_hinh["interim"]["clean_items"])
            holidays_sach = pd.read_parquet(self.cau_hinh["interim"]["clean_holidays"])

        self.bo_ket_hop = ket_hop.BoKetHop(orders_sach, items_sach, holidays_sach)
        bang_ket_hop = self.bo_ket_hop.gop_bang()

        bang_ket_hop.to_parquet(self.cau_hinh["interim"]["merged_data"], index = False)
        bang_ket_hop.to_csv(self.cau_hinh["processed"], index = False)
        self.danh_dau(self.cau_hinh["trang_thai_chuong_trinh"][2])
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
        self.kiem_tra_buoc_truoc(self.cau_hinh["trang_thai_chuong_trinh"][3])
        self.reset_trang_thai(self.cau_hinh["trang_thai_chuong_trinh"][3])

        if du_lieu_ket_hop is None:
            du_lieu_ket_hop = pd.read_parquet(self.cau_hinh["interim"]["merged_data"])
        self.bo_phan_tich = phan_tich.BoPhanTich(du_lieu_ket_hop)
        self.ket_qua = self.bo_phan_tich.tra_loi_cau_hoi()

        self.danh_dau(self.cau_hinh["trang_thai_chuong_trinh"][3])
        return self.ket_qua

    def chay_bieu_do(self, du_lieu_ket_hop: pd.DataFrame = None) -> list[Path]:
        """Chay buoc ve bieu do
        
        Tham so:
            du_lieu_ket_hop: DataFrame duoc gop tu ba bang du lieu
            
        Tra ve:
            List cac duong dan toi noi luu bieu do

        Ngoai le:
            Chua thuc hien buoc phan_tich
        """
        self.kiem_tra_buoc_truoc(self.cau_hinh["trang_thai_chuong_trinh"][4])
        self.reset_trang_thai(self.cau_hinh["trang_thai_chuong_trinh"][4])

        if du_lieu_ket_hop is None:
            du_lieu_ket_hop = pd.read_parquet(self.cau_hinh["interim"]["merged_data"])
        self.bo_bieu_do = bieu_do.BoBieuDo(du_lieu_ket_hop)
        self.duong_dan = self.bo_bieu_do.ve_bieu_do_phan_tich(self.cau_hinh["thu_muc_ra"])

        self.danh_dau(self.cau_hinh["trang_thai_chuong_trinh"][4])
        return self.duong_dan

    def chay_tat_ca(self, duong_dan_1: str|Path, duong_dan_2: str|Path, 
                 duong_dan_3: str|Path) -> dict:
        """Chay toan bo chuong trinh
        
        Tham so:
            duong_dan_1: Duong dan toi noi luu du lieu orders
            duong_dan_2: Duong dan toi noi luu du lieu items
            duong_dan_3: Duong dan toi noi luu du lieu holidays

        Tra ve:
            Dict gom ket qua cua cac cau hoi phan tich duoc thuc hien

        Ngoai le:
            Thieu duong dan de thuc hien nap du lieu
        """
        if duong_dan_1 == '' or duong_dan_2 == '' or duong_dan_3 == '':
            raise LoiQuyTrinh("Thieu duong dan de thuc hien nap du lieu")
        elif duong_dan_1 is None or duong_dan_2 is None or duong_dan_3 is None:
            raise LoiQuyTrinh("Thieu duong dan de thuc hien nap du lieu")
        self.chay_nap(duong_dan_1, duong_dan_2, duong_dan_3)
        print("Da nap xong")
        orders_sach, items_sach, holidays_sach = self.chay_lam_sach(self.orders, self.items, self.holidays)
        print("Da lam sach xong")
        du_lieu_ket_hop = self.chay_ket_hop(orders_sach, items_sach, holidays_sach)
        print("Da ket hop xong")
        self.chay_phan_tich(du_lieu_ket_hop)
        print("Da phan tich xong")
        self.chay_bieu_do(du_lieu_ket_hop)
        print("Da ve bieu do va xuat ket qua xong")
        return self.ket_qua


if __name__ == "__main__":
    cau_hinh_chung = cau_hinh.doc_cau_hinh("cau_hinh.yaml")
    quy_trinh = QuyTrinhPhanTich(cau_hinh_chung)
    quy_trinh.chay_tat_ca(*cau_hinh_chung["duong_dan"].values())