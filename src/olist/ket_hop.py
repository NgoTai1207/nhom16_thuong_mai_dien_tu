import pandas as pd

try:
    from . import cau_hinh
except ImportError:
    import cau_hinh

try:
    from olist.ngoai_le import LoiKetHop
except ImportError:
    from ngoai_le import LoiKetHop


class BoKetHop:
    """Lop BoKetHop dung de xu ly cac cong viec lien quan den gop bang du lieu

    Thuoc tinh:
        bang_orders: du lieu orders sau khi duoc lam sach
        bang_items: du lieu order_items sau khi duoc lam sach
        bang_holidays: du lieu holidays sau khi duoc lam sach
    """

    cau_hinh = None
    COT_ORDERS = None
    COT_ITEMS = None
    COT_HOLIDAYS = None
    COT_SAU_KET_HOP = None
    NGAY_THUONG = None

    @classmethod
    def cai_dat_cau_hinh(cls, cau_hinh: dict) -> None:
        """Cap nhat cau hinh chung cua lop BoKetHop

        Tham so:
            cau_hinh: Cau hinh cua do an

        Tra ve:
            Khong co

        Ngoai le:
            Khong co
        """
        cls.cau_hinh = cau_hinh
        cls.COT_ORDERS = cau_hinh["cac_cot_orders"]
        cls.COT_ITEMS = cau_hinh["cac_cot_items"]
        cls.COT_HOLIDAYS = cau_hinh["cac_cot_holidays"]
        cls.COT_SAU_KET_HOP = cau_hinh["cac_cot_sau_ket_hop"]
        cls.NGAY_THUONG = cau_hinh["ngay_thuong"]

    def __init__(
        self,
        bang_orders: pd.DataFrame,
        bang_items: pd.DataFrame,
        bang_holidays: pd.DataFrame,
    ):
        """Khoi tao lop BoKetHop"""
        self.bang_orders = bang_orders
        self.bang_items = bang_items
        self.bang_holidays = bang_holidays

    @staticmethod
    def tien_moi_don(df: pd.DataFrame) -> pd.DataFrame:
        """Tinh tong tien cho moi don hang ung voi ma_don_hang

        Tham so:
            df: DataFrame items chua cot ma_don_hang va cot gia_tien

        Tra ve:
            DataFrame: bang co chua cot tong_tien la tong gia tri cua
            san pham ung voi ma_don_hang

        Ngoai le:
            LoiKetHop: DataFrame dau vao la rong
        """
        if df.empty:
            raise LoiKetHop("DataFrame dau vao la rong")
        ket_qua = (
            df.groupby(BoKetHop.COT_ITEMS[0], as_index=False)[BoKetHop.COT_ITEMS[5]]
            .sum()
            .round(2)
            .rename(columns={BoKetHop.COT_ITEMS[5]: BoKetHop.COT_SAU_KET_HOP[3]})
        )
        return ket_qua

    @staticmethod
    def giu_lai_cot(df: pd.DataFrame, *cac_cot: tuple) -> pd.DataFrame:
        """Tra ve DataFrame chua cac cot trong cac_cot

        Tham so:
            df: DataFrame can bo bot cot khong can thiet
            cac_cot: cac cot du lieu muon giu lai

        Tra ve:
            DataFrame voi cac cot duoc giu lai

        Ngoai le:
            LoiKetHop: Thieu DataFrame hoac thieu cot can giu lai
        """
        if df.empty or cac_cot == ():
            raise LoiKetHop("Thieu DataFrame hoac thieu cot can giu lai")
        return df[list(cac_cot)]

    def gop_bang(self) -> pd.DataFrame:
        """Gop ba bang du lieu, tra ve DataFrame voi cac cot can cho
        viec phan tich

        Tham so:
            Khong co

        Tra ve:
            DataFrame sau khi gop cac bang du lieu cua doi tuong

        Ngoai le:
            Khong co
        """
        bang_tien_don = BoKetHop.tien_moi_don(self.bang_items)
        trung_gian = pd.merge(
            self.bang_orders, bang_tien_don, on=BoKetHop.COT_ORDERS[0], how="left"
        )
        ket_qua = (
            pd.merge(
                trung_gian,
                self.bang_holidays,
                left_on=BoKetHop.COT_ORDERS[3],
                right_on=BoKetHop.COT_HOLIDAYS[0],
                how="left",
            )
            .drop(columns=[BoKetHop.COT_HOLIDAYS[0]])
            .fillna(
                {
                    BoKetHop.COT_SAU_KET_HOP[3]: 0,
                    BoKetHop.COT_SAU_KET_HOP[4]: BoKetHop.NGAY_THUONG,
                }
            )  # Ngay khong phai ngay le thi dien "Ngay thuong", don hang nao khong co trong bang_items thi tong_tien = 0
            .sort_values(by=[BoKetHop.COT_SAU_KET_HOP[2]], ascending=True)
            .reset_index(drop=True)
        )
        return BoKetHop.giu_lai_cot(ket_qua, *BoKetHop.COT_SAU_KET_HOP)


def gop_ba_bang(
    bang_orders: pd.DataFrame, bang_items: pd.DataFrame, bang_holidays: pd.DataFrame
) -> pd.DataFrame:
    """Gop ba bang du lieu va giu lai cac cot can thiet

    Tham so:
        bang_orders: du lieu orders da lam sach
        bang_items: du lieu order_items da lam sach
        bang_holidays: du lieu holidays da lam sach

    Tra ve:
        DataFrame voi moi dong gom ma_don_hang, trang_thai, ngay_dat_hang,
        tong_tien, ten_ngay_le

    Ngoai le:
        LoiKetHop: Thieu DataFrame dau vao bat buoc
    """
    if bang_orders.empty or bang_items.empty or bang_holidays.empty:
        raise LoiKetHop("Thieu DataFrame dau vao bat buoc")
    doi_tuong = BoKetHop(bang_orders, bang_items, bang_holidays)
    return doi_tuong.gop_bang()


if __name__ == "__main__":
    cau_hinh_chung = cau_hinh.doc_cau_hinh("cau_hinh.yaml")
    BoKetHop.cai_dat_cau_hinh(cau_hinh_chung)
    bang_orders = pd.read_parquet("data/interim/clean_orders.parquet")
    bang_items = pd.read_parquet("data/interim/clean_items.parquet")
    bang_holidays = pd.read_parquet("data/interim/clean_holidays.parquet")
    bang = gop_ba_bang(bang_orders, bang_items, bang_holidays)
    print(bang.head())
    print("So o trong o moi cot:")
    print(bang.isna().sum())
    print("So dong va cot cua bang:", bang.shape)
