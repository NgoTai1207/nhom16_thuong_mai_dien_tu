import yaml

with open("cau_hinh.yaml", "r", encoding="utf-8") as f:
    cau_hinh = yaml.safe_load(f)

DUONG_DAN_ORDERS = cau_hinh["duong_dan"]["data_orders"]
DUONG_DAN_ITEMS = cau_hinh["duong_dan"]["data_items"]
DUONG_DAN_HOLIDAYS = cau_hinh["duong_dan"]["data_holidays"]

NAM_PHAN_TICH = cau_hinh["nam_phan_tich"]

COT_ORDERS = cau_hinh["cac_cot_orders"]
COT_ITEMS = cau_hinh["cac_cot_items"]
COT_HOLIDAYS = cau_hinh["cac_cot_holidays"]
COT_SAU_KET_HOP = cau_hinh["cac_cot_sau_ket_hop"]

NGAY_THUONG = cau_hinh["ngay_thuong"]
LOAI_NGAY = cau_hinh["loai_ngay"]

TRANG_THAI = cau_hinh["trang_thai_doanh_thu"]

BIEU_DO_DON_HANG_TB = cau_hinh["thong_so_bieu_do"]["don_hang_tb"]
BIEU_DO_DOANH_THU_TB = cau_hinh["thong_so_bieu_do"]["doanh_thu_tb"]
BIEU_DO_DON_HANG_TB_NAM = cau_hinh["thong_so_bieu_do"]["don_hang_tb_nam"]
BIEU_DO_DOANH_THU_TB_NAM = cau_hinh["thong_so_bieu_do"]["doanh_thu_tb_nam"]



THU_MUC_RA = cau_hinh["thu_muc_ra"]
THU_MUC_KET_QUA = cau_hinh["thu_muc_ket_qua"]

if __name__ == "__main__":
    print(DUONG_DAN_HOLIDAYS)
    print(BIEU_DO_DON_HANG_TB)
    print(THU_MUC_RA)
    print(COT_SAU_KET_HOP)
