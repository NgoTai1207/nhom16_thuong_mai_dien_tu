import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime as dt
from pathlib import Path

class BoBieuDo:
    so_lan_goi = 0

    def __init__(self, df: pd.DataFrame):
        self.du_lieu = df
        
    def tong_hop_thang(self):
        df = self.du_lieu
        df["ngay_dat_hang"] = pd.to_datetime(df["ngay_dat_hang"]) #sau nhớ xóa và xóa thư viện datetime
        bang = {"thang": range(1,13)}
        for i in range(1,13):
            df_thang = df.loc[df["ngay_dat_hang"].dt.month == i]
            df_thuong = df_thang.loc[df_thang["ten_ngay_le"] == "Ngay thuong"]
            df_le = df_thang.loc[df_thang["ten_ngay_le"] != "Ngay thuong"]
            don_hang = df_thang["ma_don_hang"].nunique()
            doanh_thu = df_thang.loc[df_thang["trang_thai"] == "delivered"]["tong_tien"].sum()
            don_hang_le = df_le["ma_don_hang"].nunique()
            don_hang_thuong = df_thuong["ma_don_hang"].nunique()
            doanh_thu_le = df_le.loc[df_le["trang_thai"] == "delivered"]["tong_tien"].sum()
            doanh_thu_thuong = df_thuong.loc[df_thuong["trang_thai"] == "delivered"]["tong_tien"].sum()
            le_theo_thang = df_le["ngay_dat_hang"].nunique()
            thuong_theo_thang = df_thuong["ngay_dat_hang"].nunique()
            if le_theo_thang == 0:
                tb_don_le, tb_doanh_thu_le = 0, 0
            else: 
                tb_don_le, tb_doanh_thu_le = don_hang_le / le_theo_thang, doanh_thu_le / le_theo_thang
            tb_don_thuong, tb_doanh_thu_thuong = don_hang_thuong / thuong_theo_thang, doanh_thu_thuong / thuong_theo_thang
            bang.setdefault("don_hang", []).append(don_hang)
            bang.setdefault("doanh_thu", []).append(doanh_thu)
            bang.setdefault("don_hang_le", []).append(don_hang_le)
            bang.setdefault("don_hang_thuong", []).append(don_hang_thuong)
            bang.setdefault("doanh_thu_le", []).append(doanh_thu_le)
            bang.setdefault("doanh_thu_thuong", []).append(doanh_thu_thuong)
            bang.setdefault("tb_don_le", []).append(tb_don_le)
            bang.setdefault("tb_don_thuong", []).append(tb_don_thuong)
            bang.setdefault("tb_doanh_thu_le", []).append(tb_doanh_thu_le)
            bang.setdefault("tb_doanh_thu_thuong", []).append(tb_doanh_thu_thuong)
        return pd.DataFrame(bang)

    @staticmethod
    def bieu_do_cot_nhom(du_lieu_x, du_lieu_y1, du_lieu_y2, thu_muc_ra, **tuy_chon):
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
        p = Path(thu_muc_ra)
        duong_dan = p/f"bieu_do_{BoBieuDo.so_lan_goi}.png"
        p.mkdir(parents= True, exist_ok= True, )
        fig.savefig(duong_dan, dpi= 300)
        plt.close(fig)
        return Path(duong_dan)


if __name__ == "__main__":
    du_lieu = pd.read_csv("data/processed/data_clean.csv")
    ve = BoBieuDo(du_lieu)
    bang = ve.tong_hop_thang()
    duong_dan_1 = BoBieuDo.bieu_do_cot_nhom(bang["thang"], bang["tb_don_le"], bang["tb_don_thuong"], "src/olist/hinh_tam_thoi",
                            tieu_de= "Biểu đồ số lượng đơn hàng trung bình giữa ngày lễ và ngày thường theo từng tháng",
                            ten_x= "Tháng", ten_y = "Số lượng đơn hàng",
                            bieu_do_1= "Ngày lễ", bieu_do_2="Ngày thường",
                            vi_tri_chu_thich= "upper left")    
    duong_dan_2 = BoBieuDo.bieu_do_cot_nhom(bang["thang"], bang["tb_doanh_thu_le"], bang["tb_doanh_thu_thuong"], "src/olist/hinh_tam_thoi",
                            tieu_de= "Biểu đồ doanh thu trung bình giữa ngày lễ và ngày thường theo từng tháng",
                            ten_x= "Tháng", ten_y = "Doanh thu (BRL)",
                            bieu_do_1= "Ngày lễ", bieu_do_2="Ngày thường",
                            vi_tri_chu_thich= "upper left")
    print(duong_dan_1, duong_dan_2)
    

    
