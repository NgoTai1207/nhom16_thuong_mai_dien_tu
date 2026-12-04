import pandas as pd
import nap, lam_sach_du_lieu, ket_hop, phan_tich, bieu_do, cau_hinh

class QuyTrinhPhanTich:

    def __init__(self):
        self.orders = None
        self.items = None
        self.holidays = None

        self.bo_lam_sach = lam_sach_du_lieu.BoLamSach(cau_hinh.NAM_PHAN_TICH)
        self.bo_ket_hop = None
        self.bo_phan_tich = None
        self.bo_bieu_do = None

        self.ket_qua = None
        self.duong_dan = []

    def chay_nap(self, duong_dan_1, duong_dan_2, duong_dan_3):
        self.orders = nap.nap_du_lieu(duong_dan_1)
        self.items = nap.nap_du_lieu(duong_dan_2)
        self.holidays = nap.nap_du_lieu(duong_dan_3)

        self.orders.to_parquet(cau_hinh.INTERIM_RAW_ORDERS, index = False)
        self.items.to_parquet(cau_hinh.INTERIM_RAW_ITEMS, index = False)
        self.holidays.to_parquet(cau_hinh.INTERIM_RAW_HOLIDAYS, index = False)
        return self.orders, self.items, self.holidays

    def chay_lam_sach(self, orders = None, items = None, holidays = None):
        if orders is None:
            orders = pd.read_parquet(cau_hinh.INTERIM_RAW_ORDERS)
            items = pd.read_parquet(cau_hinh.INTERIM_RAW_ITEMS)
            holidays = pd.read_parquet(cau_hinh.INTERIM_RAW_HOLIDAYS)

        orders_sach = self.bo_lam_sach.lam_sach(orders)
        items_sach = self.bo_lam_sach.lam_sach(items)
        holidays_sach = self.bo_lam_sach.lam_sach(holidays)

        orders_sach.to_parquet(cau_hinh.INTERIM_CLEAN_ORDERS, index = False)
        items_sach.to_parquet(cau_hinh.INTERIM_CLEAN_ITEMS, index = False)
        holidays_sach.to_parquet(cau_hinh.INTERIM_CLEAN_HOLIDAYS, index = False)
        return orders_sach, items_sach, holidays_sach

    def chay_ket_hop(self, orders_sach = None, items_sach = None, holidays_sach = None):
        if orders_sach is None:
            orders_sach = pd.read_parquet(cau_hinh.INTERIM_CLEAN_ORDERS)
            items_sach = pd.read_parquet(cau_hinh.INTERIM_CLEAN_ITEMS)
            holidays_sach = pd.read_parquet(cau_hinh.INTERIM_CLEAN_HOLIDAYS)

        self.bo_ket_hop = ket_hop.BoKetHop(orders_sach, items_sach, holidays_sach)
        bang_ket_hop = self.bo_ket_hop.gop_bang()

        bang_ket_hop.to_parquet(cau_hinh.INTERIM_MERGED_DATA, index = False)
        bang_ket_hop.to_csv(cau_hinh.PROCESSED, index = False)
        return bang_ket_hop

    def chay_phan_tich(self, du_lieu_ket_hop = None):
        if du_lieu_ket_hop is None:
            du_lieu_ket_hop = pd.read_parquet(cau_hinh.INTERIM_MERGED_DATA)
        self.bo_phan_tich = phan_tich.BoPhanTich(du_lieu_ket_hop)
        self.ket_qua = self.bo_phan_tich.tra_loi_cau_hoi()

    def chay_bieu_do(self, du_lieu_ket_hop = None):
        if du_lieu_ket_hop is None:
            du_lieu_ket_hop = pd.read_parquet(cau_hinh.INTERIM_MERGED_DATA)
        self.bo_bieu_do = bieu_do.BoBieuDo(du_lieu_ket_hop)
        self.duong_dan = self.bo_bieu_do.ve_bieu_do_phan_tich(cau_hinh.THU_MUC_RA)

    def chay_tat_ca(self, duong_dan_1, duong_dan_2, duong_dan_3):
        self.chay_nap(duong_dan_1, duong_dan_2, duong_dan_3)
        print("Da nap xong")
        orders_sach, items_sach, holidays_sach = self.chay_lam_sach(self.orders, self.items, self.holidays)
        print("Da lam sach xong")
        du_lieu_ket_hop = self.chay_ket_hop(orders_sach, items_sach, holidays_sach)
        print("Da ket hop xong")
        self.chay_phan_tich(du_lieu_ket_hop)
        self.chay_bieu_do(du_lieu_ket_hop)
        print("Da ve bieu do va xuat ket qua xong")
        return self.ket_qua


if __name__ == "__main__":
    quy_trinh = QuyTrinhPhanTich()
    quy_trinh.chay_tat_ca(cau_hinh.DUONG_DAN_ORDERS, cau_hinh.DUONG_DAN_ITEMS, cau_hinh.DUONG_DAN_HOLIDAYS)