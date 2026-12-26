from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

try:
    from . import cau_hinh, phan_tich
except ImportError:
    import cau_hinh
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

    so_lan_ve_bieu_do = 0
    so_lan_ve_bang = 0
    cau_hinh = None
    COT_SAU_KET_HOP = None
    NGAY_THUONG = None
    LOAI_NGAY = None
    THU_MUC_RA = None
    BIEU_DO_DON_HANG_TB = None
    BIEU_DO_DOANH_THU_TB = None
    BIEU_DO_DON_HANG_TB_NAM = None
    BIEU_DO_DOANH_THU_TB_NAM = None

    @classmethod
    def cai_dat_cau_hinh(cls, cau_hinh: dict) -> None:
        """Cap nhat cau hinh chung cua lop BoBieuDo

        Tham so:
            cau_hinh: Cau hinh cua do an

        Tra ve:
            Khong co

        Ngoai le:
            Khong co
        """
        cls.cau_hinh = cau_hinh
        cls.COT_SAU_KET_HOP = cau_hinh["cac_cot_sau_ket_hop"]
        cls.LOAI_NGAY = cau_hinh["loai_ngay"]
        cls.THU_MUC_RA = cau_hinh["thu_muc_ra"]
        cls.BIEU_DO_DON_HANG_TB = cau_hinh["thong_so_bieu_do"]["don_hang_tb"]
        cls.BIEU_DO_DOANH_THU_TB = cau_hinh["thong_so_bieu_do"]["doanh_thu_tb"]
        cls.BIEU_DO_DON_HANG_TB_NAM = cau_hinh["thong_so_bieu_do"]["don_hang_tb_nam"]
        cls.BIEU_DO_DOANH_THU_TB_NAM = cau_hinh["thong_so_bieu_do"]["doanh_thu_tb_nam"]

    def __init__(self, df: pd.DataFrame):
        phan_tich.BoPhanTich.cai_dat_cau_hinh(BoBieuDo.cau_hinh)
        self.du_lieu = phan_tich.BoPhanTich(df)

    @staticmethod
    def xuat_hinh(fig: plt.Figure, thu_muc_ra: str | Path) -> Path:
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
        p = Path(thu_muc_ra) / "hinh"
        duong_dan = p / f"bieu_do_{BoBieuDo.so_lan_ve_bieu_do}.png"
        p.mkdir(parents=True, exist_ok=True)
        fig.savefig(duong_dan, dpi=300)
        plt.close(fig)
        return Path(duong_dan)

    @staticmethod
    def xuat_bang(bang: pd.DataFrame, thu_muc_ra: str | Path) -> Path:
        """Xuat bang du lieu vao thu_muc_ra

        Tham so:
            bang: Bang du lieu
            thu_muc_ra: Noi luu bang du lieu sau khi chay lenh

        Tra ve:
            Duong dan chi toi noi luu bang

        Ngoai le:
            Thieu thu muc xuat bang
        """
        if thu_muc_ra == "" or thu_muc_ra is None:
            raise LoiVeBieuDo("Thieu thu muc xuat bang")
        BoBieuDo.so_lan_ve_bang += 1
        p = Path(thu_muc_ra) / "bang"
        duong_dan = p / f"bang_{BoBieuDo.so_lan_ve_bang}.csv"
        p.mkdir(parents=True, exist_ok=True)
        bang.to_csv(duong_dan, encoding="utf-8-sig", index=False)
        return Path(duong_dan)

    @staticmethod
    def bieu_do_cot(
        du_lieu_x: pd.Series,
        du_lieu_y: pd.Series,
        thu_muc_ra: str | Path,
        **tuy_chon: dict,
    ) -> Path:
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
        BoBieuDo.so_lan_ve_bieu_do += 1  # Dem so lan goi cac ham ve bieu do
        fig, ax = plt.subplots()
        width = 0.4
        cot = ax.bar(
            du_lieu_x,
            du_lieu_y,
            width=width,
            label=tuy_chon["bieu_do"],
            color=tuy_chon["mau"],
        )
        ax.bar_label(cot, fmt="%d", padding=2, fontsize=9)
        ax.grid(axis="y", linestyle="--", alpha=0.6)
        ax.set_axisbelow(True)

        ax.set_title(tuy_chon["tieu_de"], wrap=True, pad=15)
        ax.set_xlabel(tuy_chon["ten_x"])
        ax.set_xticks(du_lieu_x)
        ax.set_ylabel(tuy_chon["ten_y"])
        ax.ticklabel_format(axis="y", style="plain")
        ax.set_ylim(0, du_lieu_y.max() * 1.1)
        return BoBieuDo.xuat_hinh(fig, thu_muc_ra)

    @staticmethod
    def bieu_do_cot_nhom(
        du_lieu_x: pd.Series,
        du_lieu_y1: pd.Series,
        du_lieu_y2: pd.Series,
        thu_muc_ra: str | Path,
        **tuy_chon: dict,
    ) -> Path:
        """Ve bieu do cot, moi gia tri x co 2 cot bieu do tuong ung

        Tham so:
            du_lieu_x: Series chua du lieu o truc x
            du_lieu_y1: Series chua du lieu o truc y, danh cho cot 1
            du_lieu_y2: Series chua du lieu o truc y, danh cho cot 2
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
        BoBieuDo.so_lan_ve_bieu_do += 1
        fig, ax = plt.subplots()
        width = 0.35
        ax.bar(
            [i - width / 2 for i in du_lieu_x],
            du_lieu_y1,
            label=tuy_chon["bieu_do_1"],
            width=width,
            color=tuy_chon["mau"][0],
        )
        ax.bar(
            [i + width / 2 for i in du_lieu_x],
            du_lieu_y2,
            label=tuy_chon["bieu_do_2"],
            width=width,
            color=tuy_chon["mau"][1],
        )

        ax.set_title(tuy_chon["tieu_de"], wrap=True, pad=15)
        ax.set_xlabel(tuy_chon["ten_x"])
        ax.set_xticks(du_lieu_x)
        ax.set_ylabel(tuy_chon["ten_y"])
        ax.ticklabel_format(axis="y", style="plain")
        ax.grid(axis="y", linestyle="--", alpha=0.6)
        ax.set_axisbelow(True)
        ax.legend(loc=tuy_chon["vi_tri_chu_thich"])
        return BoBieuDo.xuat_hinh(fig, thu_muc_ra)

    def ve_bieu_do_cau_2(self, thu_muc_ra: str | Path) -> list[Path]:
        """Ve bieu do so don hang trung binh theo tung thang giua ngay le va ngay thuong

        Tham so:
            thu_muc_ra: Noi luu hinh bieu do va bang sau khi chay lenh

        Tra ve:
            List duong dan toi noi luu bieu do va bang

        Ngoai le:
            Khong co
        """
        bang = self.du_lieu.tra_loi_cau_2()
        duong_dan_hinh = BoBieuDo.bieu_do_cot_nhom(
            bang["thang"],
            bang["don_trung_binh_ngay_le"],
            bang["don_trung_binh_ngay_thuong"],
            thu_muc_ra,
            **BoBieuDo.BIEU_DO_DON_HANG_TB,
        )
        duong_dan_bang = BoBieuDo.xuat_bang(bang, thu_muc_ra)
        return [duong_dan_hinh, duong_dan_bang]

    def ve_bieu_do_cau_3(self, thu_muc_ra: str | Path) -> list[Path]:
        """Ve bieu do doanh thu trung binh theo tung thang giua ngay le va ngay thuong

        Tham so:
            thu_muc_ra: Noi luu hinh bieu do va bang sau khi chay lenh

        Tra ve:
            List duong dan toi noi luu bieu do va bang

        Ngoai le:
            Khong co
        """
        bang = self.du_lieu.tra_loi_cau_3()
        duong_dan_hinh = BoBieuDo.bieu_do_cot_nhom(
            bang["thang"],
            bang["doanh_thu_trung_binh_ngay_le"],
            bang["doanh_thu_trung_binh_ngay_thuong"],
            thu_muc_ra,
            **BoBieuDo.BIEU_DO_DOANH_THU_TB,
        )
        duong_dan_bang = BoBieuDo.xuat_bang(bang, thu_muc_ra)
        return [duong_dan_hinh, duong_dan_bang]

    def ve_bieu_do_cau_4(self, thu_muc_ra: str | Path) -> list[Path]:
        """Ve bieu do so don hang va doanh thu trung binh cua ngay le
        va ngay thuong trong nam

        Tham so:
            thu_muc_ra: Noi luu hinh bieu do va bang sau khi chay lenh

        Tra ve:
            List duong dan toi noi luu hai bieu do va mot bang

        Ngoai le:
            Khong co
        """
        bang = self.du_lieu.tra_loi_cau_4()
        bang["bang_so_sanh"]["loai_ngay"] = BoBieuDo.LOAI_NGAY
        duong_dan_hinh_1 = self.bieu_do_cot(
            bang["bang_so_sanh"]["loai_ngay"],
            bang["bang_so_sanh"]["don_trung_binh_ngay"],
            thu_muc_ra,
            **BoBieuDo.BIEU_DO_DON_HANG_TB_NAM,
        )
        duong_dan_hinh_2 = self.bieu_do_cot(
            bang["bang_so_sanh"]["loai_ngay"],
            bang["bang_so_sanh"]["doanh_thu_trung_binh_ngay"],
            thu_muc_ra,
            **BoBieuDo.BIEU_DO_DOANH_THU_TB_NAM,
        )
        duong_dan_bang = BoBieuDo.xuat_bang(bang["bang_so_sanh"], thu_muc_ra)
        return [duong_dan_hinh_1, duong_dan_hinh_2, duong_dan_bang]

    def ve_bieu_do_phan_tich(self, thu_muc_ra: str | Path) -> list[Path]:
        """Ve 4 bieu do cho cac cau hoi phan tich du lieu

        Tham so:
            thu_muc_ra: Noi luu hinh bieu do va bang sau khi chay lenh

        Tra ve:
            List cac duong dan tuong ung voi tung bieu do va bang du lieu

        Ngoai le:
            Khong co
        """
        cau_1 = self.du_lieu.tra_loi_cau_1()
        du_lieu_bang_1 = pd.DataFrame(cau_1, index=[0])
        bang_1 = self.xuat_bang(du_lieu_bang_1, thu_muc_ra)
        hinh_1, bang_2 = self.ve_bieu_do_cau_2(thu_muc_ra)
        hinh_2, bang_3 = self.ve_bieu_do_cau_3(thu_muc_ra)
        hinh_3, hinh_4, bang_4 = self.ve_bieu_do_cau_4(thu_muc_ra)
        return [hinh_1, hinh_2, hinh_3, hinh_4, bang_1, bang_2, bang_3, bang_4]


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve 4 bieu do va ba bang du lieu theo cac cau hoi phan tich

    Tham so:
        df: DataFrame sau khi lam sach va ket hop
        thu_muc_ra: Noi luu hinh bieu do va bang sau khi chay lenh

    Tra ve:
        List cac duong dan tuong ung voi tung bieu do va bang du lieu

    Ngoai le:
        Thieu du lieu bat buoc
        Thieu thu muc xuat bieu do
    """
    if df.empty:
        raise LoiVeBieuDo("Thieu du lieu bat buoc")
    if thu_muc_ra == "" or thu_muc_ra is None:
        raise LoiVeBieuDo("Thieu thu muc xuat bieu do")
    du_lieu_ve = BoBieuDo(df)
    duong_dan = du_lieu_ve.ve_bieu_do_phan_tich(thu_muc_ra)
    return duong_dan


if __name__ == "__main__":
    cau_hinh_chung = cau_hinh.doc_cau_hinh("cau_hinh.yaml")
    BoBieuDo.cai_dat_cau_hinh(cau_hinh_chung)
    du_lieu = pd.read_csv("data/processed/clean_data.csv")
    ket_qua = ve_bieu_do(du_lieu, BoBieuDo.THU_MUC_RA)
    print(ket_qua)
    try:
        print(ve_bieu_do(pd.DataFrame(), BoBieuDo.THU_MUC_RA))
    except LoiVeBieuDo as er:
        print(f"Truong hop du lieu rong: {er}")

    try:
        print(ve_bieu_do(du_lieu, ""))
    except LoiVeBieuDo as er:
        print(f"Truong hop khong co thu muc: {er}")
