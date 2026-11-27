"""Lam sach du lieu 3 bang (orders, order_items, holiday) bang lop BoLamSach."""
import pandas as pd

NAM_PHAN_TICH = 2017

# Cac cot bat buoc cua tung bang (ten cot da duoc doi sang tieng Viet o nap.py)
COT_ORDERS = ["ma_don_hang", "ma_khach_hang", "trang_thai", "ngay_dat_hang",
              "thoi_gian_duyet_don", "ngay_van_chuyen_kho", "ngay_giao_khach", "ngay_du_kien"]
COT_ITEMS = ["ma_don_hang", "ma_san_pham_trong_don", "ma_san_pham", "ma_nguoi_ban",
             "ngay_giao_cham_nhat", "gia_tien", "phi_van_chuyen"]
COT_HOLIDAY = ["ngay", "ngay_trong_tuan", "ten_ngay_le", "loai_ngay_le"]


class LoiLamSach(Exception):
    """Loi chung khi lam sach du lieu."""


class BangRongError(LoiLamSach):
    """Bang du lieu dua vao la rong hoac khong phai DataFrame."""


class ThieuCotError(LoiLamSach):
    """Bang du lieu thieu cot bat buoc hoac khong nhan dang duoc bang."""


class BoLamSach:
    """Lam sach DataFrame cua bang orders, order_items hoac holiday.

    Bang duoc nhan dang qua ten cot. Du lieu dau vao khong bi sua.
    """

    def __init__(self, nam: int = NAM_PHAN_TICH) -> None:
        """Khoi tao bo lam sach.

        Tham so:
            nam: nam can giu lai (dung cho bang orders va holiday).
        """
        self.nam = nam
        self._dataframe = None

    @property
    def dataframe(self) -> pd.DataFrame | None:
        """Ban sao ket qua lam sach gan nhat (None neu chua lam sach)."""
        return None if self._dataframe is None else self._dataframe.copy()

    def __repr__(self) -> str:
        """Mo ta ngan gon doi tuong."""
        so_dong = 0 if self._dataframe is None else len(self._dataframe)
        return f"BoLamSach(nam={self.nam}, so_dong_ket_qua={so_dong})"

    # ----- Cac ham nho dung chung -----

    @staticmethod
    def lam_sach_chuoi(cot: pd.Series) -> pd.Series:
        """Doi cot sang chuoi, bo khoang trang hai dau, chuoi rong thanh o trong.

        Tham so:
            cot: mot cot cua bang.

        Tra ve:
            Cot kieu string da sach.
        """
        return cot.astype("string").str.strip().replace("", pd.NA)

    @staticmethod
    def lam_sach_ngay(cot: pd.Series) -> pd.Series:
        """Doi cot sang ngay (datetime), bo phan gio. Ngay thieu hoac sai thanh NaT.

        Tham so:
            cot: mot cot chua ngay dang chuoi.

        Tra ve:
            Cot kieu datetime.
        """
        return pd.to_datetime(cot, errors="coerce").dt.normalize()

    @staticmethod
    def lam_sach_so(cot: pd.Series) -> pd.Series:
        """Doi cot sang so. So sai thanh o trong.

        Tham so:
            cot: mot cot chua so.

        Tra ve:
            Cot kieu so.
        """
        return pd.to_numeric(cot, errors="coerce")

    def them_nam(self, cot: pd.Series) -> pd.Series:
        """Them nam vao ngay thieu nam, vi du "01-Jan" thanh "01-Jan-2017".

        Tham so:
            cot: cot ngay dang chuoi.

        Tra ve:
            Cot chuoi da du nam.
        """
        chuoi = self.lam_sach_chuoi(cot)
        co_nam = chuoi.str.contains(str(self.nam), na=False)
        return chuoi.where(co_nam, chuoi + "-" + str(self.nam))