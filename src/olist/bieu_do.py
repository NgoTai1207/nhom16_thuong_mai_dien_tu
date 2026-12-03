import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime as dt
from pathlib import Path
from cau_hinh import (COT_SAU_KET_HOP, NGAY_THUONG, LOAI_NGAY, TRANG_THAI,
                      THU_MUC_RA, BIEU_DO_DON_HANG_TB, 
                      BIEU_DO_DOANH_THU_TB, BIEU_DO_DON_HANG_TB_NAM, 
                      BIEU_DO_DOANH_THU_TB_NAM)
import phan_tich

try:
    from olist.ngoai_le import LoiVeBieuDo
except ImportError:
    from ngoai_le import LoiVeBieuDo

class BoBieuDo:
    """Lop BoBieuDo dung de ve cac bieu do cho bo du lieu
    
    Thuoc tinh:
        Doi tuong cua lop BoPhanTich
    """
    so_lan_goi = 0

    def __init__(self, df: pd.DataFrame):
        self.du_lieu = phan_tich.BoPhanTich(df)
        
    def tong_hop_thang(self) -> pd.DataFrame:
        """Tong hop don hang va doanh thu trung binh cua ngay le 
        va ngay thuong theo thang
        
        Tham so:
            Khong co
        
        Tra ve:
            DataFrame chua so don hang, doanh thu va trung binh cua ngay le, 
            ngay thuong theo tung thang

        Ngoai le:
            Khong co
        """
        df = self.du_lieu
        df[COT_SAU_KET_HOP[2]] = pd.to_datetime(df[COT_SAU_KET_HOP[2]]) 
        bang = {"thang": range(1,13)}
        for i in range(1,13):
            df_thang = df.loc[df[COT_SAU_KET_HOP[2]].dt.month == i]
            df_thuong = df_thang.loc[df_thang[COT_SAU_KET_HOP[4]] == NGAY_THUONG]
            df_le = df_thang.loc[df_thang[COT_SAU_KET_HOP[4]] != NGAY_THUONG]
            don_hang_le = df_le[COT_SAU_KET_HOP[0]].nunique()
            don_hang_thuong = df_thuong[COT_SAU_KET_HOP[0]].nunique()
            doanh_thu_le = df_le.loc[df_le[COT_SAU_KET_HOP[1]] == TRANG_THAI][COT_SAU_KET_HOP[3]].sum()
            doanh_thu_thuong = df_thuong.loc[df_thuong[COT_SAU_KET_HOP[1]] == TRANG_THAI][COT_SAU_KET_HOP[3]].sum()
            le_theo_thang = df_le[COT_SAU_KET_HOP[2]].nunique()
            thuong_theo_thang = df_thuong[COT_SAU_KET_HOP[2]].nunique()
            if le_theo_thang == 0:
                tb_don_le, tb_doanh_thu_le = 0, 0
            else: 
                tb_don_le, tb_doanh_thu_le = don_hang_le / le_theo_thang, doanh_thu_le / le_theo_thang
            tb_don_thuong, tb_doanh_thu_thuong = don_hang_thuong / thuong_theo_thang, doanh_thu_thuong / thuong_theo_thang
            bang.setdefault("don_hang_le", []).append(don_hang_le)
            bang.setdefault("don_hang_thuong", []).append(don_hang_thuong)
            bang.setdefault("doanh_thu_le", []).append(doanh_thu_le)
            bang.setdefault("doanh_thu_thuong", []).append(doanh_thu_thuong)
            bang.setdefault("tb_don_le", []).append(tb_don_le)
            bang.setdefault("tb_don_thuong", []).append(tb_don_thuong)
            bang.setdefault("tb_doanh_thu_le", []).append(tb_doanh_thu_le)
            bang.setdefault("tb_doanh_thu_thuong", []).append(tb_doanh_thu_thuong)
        return pd.DataFrame(bang)

    def tong_hop_nam(self):
        """Tong hop don hang va doanh thu trung binh cua ngay le 
        va ngay thuong theo nam
        
        Tham so:
            Khong co

        Tra ve:
            DataFrame chua trung binh so don hang, doanh thu cua ngay le, 
            ngay thuong theo nam phan tich

        Ngoai le:
            Khong co
        """
        df = self.du_lieu
        bang = self.tong_hop_thang()
        ket_qua = {"loai_ngay": LOAI_NGAY}
        ngay_le_nam = df.loc[df[COT_SAU_KET_HOP[4]] != NGAY_THUONG][COT_SAU_KET_HOP[2]].nunique()
        ngay_thuong = df.loc[df["ten_ngay_le"] == NGAY_THUONG][COT_SAU_KET_HOP[2]].nunique()
        ket_qua["tb_don_hang_nam"] = [sum(bang["don_hang_thuong"]) // ngay_thuong, sum(bang["don_hang_le"]) // ngay_le_nam]
        ket_qua["tb_doanh_thu_nam"] = [sum(bang["doanh_thu_thuong"]) / ngay_thuong, sum(bang["doanh_thu_le"]) / ngay_le_nam]
        return pd.DataFrame(ket_qua)

    @staticmethod
    def xuat_hinh(fig: plt.Figure, thu_muc_ra: str|Path) -> Path:
        """Xuat hinh anh bieu do vao thu_muc_ra
        
        Tham so:
            fig: Doi tuong bieu do duoc ve
            thu_muc_ra: Noi luu hinh bieu do sau khi chay lenh

        Tra ve:
            Duong dan chi toi noi luu hinh anh bieu do

        Ngoai le:
            Thieu thu muc xuat bieu do
        """
        if thu_muc_ra == "" or thu_muc_ra is None:
            raise LoiVeBieuDo("Thieu thu muc xuat bieu do")
        p = Path(thu_muc_ra)
        duong_dan = p/f"bieu_do_{BoBieuDo.so_lan_goi}.png"
        p.mkdir(parents= True, exist_ok= True)
        fig.savefig(duong_dan, dpi= 300)
        plt.close(fig)
        return Path(duong_dan)

    @staticmethod
    def bieu_do_cot(du_lieu_x: pd.Series, du_lieu_y: pd.Series, thu_muc_ra: str|Path, **tuy_chon: dict) -> Path:
        """Ve bieu do cot cho du lieu x va y voi tuy chon tuong ung
        
        Tham so:
            du_lieu_x: Series chua du lieu o truc x
            du_lieu_y: Series chua du lieu o truc y
            thu_muc_ra: Noi luu hinh bieu do sau khi chay lenh
            **tuy_chon: Thong so de ve bieu do, goi tu cau_hinh.yaml

        Tra ve:
            Duong dan chi toi noi luu hinh anh bieu do

        Ngoai le:
            Thieu du lieu bat buoc
            Thieu thu muc xuat bieu do
        """
        if du_lieu_x.empty or du_lieu_y.empty:
            raise LoiVeBieuDo("Thieu du lieu bat buoc")
        if thu_muc_ra == "" or thu_muc_ra is None:
            raise LoiVeBieuDo("Thieu thu muc xuat bieu do")
        BoBieuDo.so_lan_goi += 1 #Dem so lan goi cac ham ve bieu do
        fig, ax = plt.subplots()
        width = 0.4
        ax.bar(du_lieu_x, du_lieu_y, width= width, label= tuy_chon["bieu_do"])

        ax.set_title(tuy_chon["tieu_de"], wrap= True, pad= 15)
        ax.set_xlabel(tuy_chon["ten_x"])
        ax.set_xticks(du_lieu_x)
        ax.set_ylabel(tuy_chon["ten_y"])
        ax.ticklabel_format(axis= "y", style = "plain")
        return BoBieuDo.xuat_hinh(fig, thu_muc_ra)

    @staticmethod
    def bieu_do_cot_nhom(du_lieu_x: pd.Series, du_lieu_y1: pd.Series, 
            du_lieu_y2: pd.Series, thu_muc_ra: str|Path, **tuy_chon: dict) -> Path:
        """Ve bieu do cot, moi gia tri x co 2 cot bieu do tuong ung
        
        Tham so:
            du_lieu_x: Series chua du lieu o truc x
            du_lieu_y1: Series chua du lieu o truc y, danh cho cot 1
            thu_muc_ra: Noi luu hinh bieu do sau khi chay lenh
            **tuy_chon: Thong so de ve bieu do, goi tu cau_hinh.yaml
        
        Tra ve:
            Duong dan chi toi noi luu hinh anh bieu do
        
        Ngoai le:
            Thieu du lieu bat buoc
            Thieu thu muc xuat bieu do
        """
        if du_lieu_x.empty or du_lieu_y1.empty or du_lieu_y2.empty:
            raise LoiVeBieuDo("Thieu du lieu bat buoc")
        if thu_muc_ra == "" or thu_muc_ra is None:
            raise LoiVeBieuDo("Thieu thu muc xuat bieu do")
        BoBieuDo.so_lan_goi += 1
        fig, ax = plt.subplots()
        width = 0.35
        ax.bar([i - width/2 for i in du_lieu_x], du_lieu_y1, label = tuy_chon["bieu_do_1"], width = width)
        ax.bar([i + width/2 for i in du_lieu_x], du_lieu_y2, label = tuy_chon["bieu_do_2"], width = width)
        
        ax.set_title(tuy_chon["tieu_de"], wrap= True, pad= 15)
        ax.set_xlabel(tuy_chon["ten_x"])
        ax.set_xticks(du_lieu_x)
        ax.set_ylabel(tuy_chon["ten_y"])
        ax.ticklabel_format(axis= "y", style = "plain")
        ax.legend(loc= tuy_chon["vi_tri_chu_thich"])
        return BoBieuDo.xuat_hinh(fig, thu_muc_ra)

    def ve_bieu_do_cau_2(self, thu_muc_ra: str|Path) -> Path:
        """Ve bieu do so don hang trung binh theo tung thang giua ngay le va ngay thuong
        
        Tham so:
            thu_muc_ra: Noi luu hinh bieu do sau khi chay lenh

        Tra ve: 
            Duong dan chi toi noi luu hinh anh bieu do
        
        Ngoai le:
            Khong co
        """
        bang = self.du_lieu.tra_loi_cau_2()
        bang["thang"] = range(1,13)
        duong_dan = BoBieuDo.bieu_do_cot_nhom(bang["thang"], bang["don_trung_binh_ngay_le"], 
                                bang["don_trung_binh_ngay_thuong"], thu_muc_ra, 
                                **BIEU_DO_DON_HANG_TB)
        return duong_dan

    def ve_bieu_do_cau_3(self, thu_muc_ra: str|Path) -> Path:
        """Ve bieu do doanh thu trung binh theo tung thang giua ngay le va ngay thuong
        
        Tham so:
            thu_muc_ra: Noi luu hinh bieu do sau khi chay lenh

        Tra ve: 
            Duong dan chi toi noi luu hinh anh bieu do
        
        Ngoai le:
            Khong co
        """
        bang = self.du_lieu.tra_loi_cau_3()
        bang["thang"] = range(1,13)
        duong_dan = BoBieuDo.bieu_do_cot_nhom(bang["thang"], bang["doanh_thu_trung_binh_ngay_le"], 
                                bang["doanh_thu_trung_binh_ngay_thuong"], thu_muc_ra, 
                                **BIEU_DO_DOANH_THU_TB)
        return duong_dan

    def ve_bieu_do_cau_4(self, thu_muc_ra: str|Path) -> list[Path]:
        """Ve bieu do so don hang va doanh thu trung binh cua ngay le 
        va ngay thuong trong nam
        
        Tham so:
            thu_muc_ra: Noi luu hinh bieu do sau khi chay lenh

        Tra ve: 
            Danh sach gom 2 duong dan chi toi noi luu hinh anh bieu do
        
        Ngoai le:
            Khong co
        """
        bang = self.du_lieu.tra_loi_cau_4()
        bang["bang_so_sanh"]["loai_ngay"] = LOAI_NGAY
        duong_dan_1 = self.bieu_do_cot(bang["bang_so_sanh"]["loai_ngay"], bang["bang_so_sanh"]["don_trung_binh_ngay"], 
                                       thu_muc_ra, **BIEU_DO_DON_HANG_TB_NAM)
        duong_dan_2 = self.bieu_do_cot(bang["bang_so_sanh"]["loai_ngay"], bang["bang_so_sanh"]["doanh_thu_trung_binh_ngay"], 
                                       thu_muc_ra, **BIEU_DO_DOANH_THU_TB_NAM)
        return [duong_dan_1, duong_dan_2]

def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve 4 bieu do theo cac cau hoi phan tich tu du lieu da lam sach va ket hop

    Tham so:
        df: DataFrame sau khi lam sach va ket hop
        thu_muc_ra: Noi luu hinh bieu do sau khi chay lenh

    Tra ve:
        List cac duong dan tuong ung voi tung bieu do
    
    Ngoai le:
        Thieu du lieu bat buoc
        Thieu thu muc xuat bieu do
    """
    if df.empty:
        raise LoiVeBieuDo("Thieu du lieu bat buoc")
    if thu_muc_ra == '' or thu_muc_ra is None:
        raise LoiVeBieuDo("Thieu thu muc xuat bieu do")
    du_lieu_ve = BoBieuDo(df)
    duong_dan_1 = du_lieu_ve.ve_bieu_do_cau_2(thu_muc_ra)
    duong_dan_2 = du_lieu_ve.ve_bieu_do_cau_3(thu_muc_ra)
    duong_dan_3, duong_dan_4 = du_lieu_ve.ve_bieu_do_cau_4(thu_muc_ra)
    return [duong_dan_1, duong_dan_2, duong_dan_3, duong_dan_4]

if __name__ == "__main__":
    du_lieu = pd.read_csv("data/processed/data_clean.csv")
    ket_qua = ve_bieu_do(du_lieu, THU_MUC_RA)
    print(ket_qua)
    try:
        print(ve_bieu_do(pd.DataFrame(), THU_MUC_RA))
    except LoiVeBieuDo as er:
        print(f"Truong hop du lieu rong: {er}")

    try:
        print(ve_bieu_do(du_lieu, ''))
    except LoiVeBieuDo as er:
        print(f"Truong hop khong co thu muc: {er}")

