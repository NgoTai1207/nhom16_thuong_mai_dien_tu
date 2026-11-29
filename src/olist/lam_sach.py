"""Lam sach du lieu 3 bang (orders, order_items, holiday) bang lop BoLamSach."""

import pandas as pd

NAM_PHAN_TICH = 2017

# Cac cot cua tung bang (ten cot da duoc doi sang tieng Viet o nap.py)
COT_ORDERS = [
    "ma_don_hang",
    "ma_khach_hang",
    "trang_thai",
    "ngay_dat_hang",
    "thoi_gian_duyet_don",
    "ngay_van_chuyen_kho",
    "ngay_giao_khach",
    "ngay_du_kien",
]
COT_NGAY_ORDERS = [
    "ngay_dat_hang",
    "thoi_gian_duyet_don",
    "ngay_van_chuyen_kho",
    "ngay_giao_khach",
    "ngay_du_kien",
]
COT_ITEMS = [
    "ma_don_hang",
    "ma_san_pham_trong_don",
    "ma_san_pham",
    "ma_nguoi_ban",
    "ngay_giao_cham_nhat",
    "gia_tien",
    "phi_van_chuyen",
]
COT_HOLIDAY = ["ngay", "ngay_trong_tuan", "ten_ngay_le", "loai_ngay_le"]

# Cac cot bat buoc: dong thieu mot trong cac cot nay se bi bo
BAT_BUOC_ORDERS = ["ma_don_hang", "ngay_dat_hang"]
BAT_BUOC_ITEMS = [
    "ma_don_hang",
    "ma_san_pham",
    "ma_nguoi_ban",
    "ma_san_pham_trong_don",
    "gia_tien",
]
BAT_BUOC_HOLIDAY = ["ngay"]

# Cac cot danh muc: duoc doi sang chu thuong de chuan hoa
COT_DANH_MUC = ["trang_thai", "loai_ngay_le"]


class LoiLamSach(Exception):
    """Loi chung khi lam sach du lieu."""


class BangRongError(LoiLamSach):
    """Bang du lieu dua vao la rong hoac khong phai DataFrame."""


class ThieuCotError(LoiLamSach):
    """Bang du lieu thieu cot bat buoc hoac khong nhan dang duoc bang."""


class DuLieuKhongHopLeError(LoiLamSach):
    """Cot bat buoc chua toan gia tri thieu, khong the lam sach."""


class BoLamSach:
    """Lam sach DataFrame cua bang orders, order_items hoac holiday.

    Bang duoc nhan dang qua ten cot. Du lieu dau vao khong bi sua.
    """

    def __init__(self, nam: int = NAM_PHAN_TICH) -> None:
        """Khoi tao bo lam sach.

        Tham so:
            nam: nam can giu lai (dung cho bang orders va holiday).

        Tra ve:
            None.

        Ngoai le:
            Khong co.
        """
        self.nam = nam
        self._dataframe = None

    @property
    def dataframe(self) -> pd.DataFrame | None:
        """Ban sao ket qua lam sach gan nhat (None neu chua lam sach).

        Tham so:
            Khong co.

        Tra ve:
            Ban sao DataFrame ket qua hoac None.

        Ngoai le:
            Khong co.
        """
        if self._dataframe is None:
            return None
        return self._dataframe.copy()

    def __repr__(self) -> str:
        """Mo ta ngan gon doi tuong.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi thong tin trang thai cua BoLamSach.

        Ngoai le:
            Khong co.
        """
        so_dong = 0
        if self._dataframe is not None:
            so_dong = len(self._dataframe)
        return f"BoLamSach(nam={self.nam}, so_dong_ket_qua={so_dong})"

    # ----- Cac ham nho dung chung (tu giai doan chuan bi) -----

    @staticmethod
    def lam_sach_chuoi(cot: pd.Series, viet_thuong: bool = False) -> pd.Series:
        """Doi cot sang chuoi, bo khoang trang hai dau, chuoi rong thanh o trong.

        Tham so:
            cot: mot cot cua bang.
            viet_thuong: True neu la cot danh muc (doi sang chu thuong).

        Tra ve:
            Cot kieu string da sach.

        Ngoai le:
            Khong co.
        """
        chuoi = cot.astype("string").str.strip()
        if viet_thuong:
            chuoi = chuoi.str.lower()
        return chuoi.replace("", pd.NA)

    @staticmethod
    def lam_sach_ngay(cot: pd.Series) -> pd.Series:
        """Doi cot sang ngay (datetime), bo phan gio. Ngay thieu hoac sai thanh NaT.

        Tham so:
            cot: mot cot chua ngay dang chuoi.

        Tra ve:
            Cot kieu datetime.

        Ngoai le:
            Khong co.
        """
        return pd.to_datetime(cot, errors="coerce").dt.normalize()

    @staticmethod
    def lam_sach_so(cot: pd.Series) -> pd.Series:
        """Doi cot sang so. So sai thanh o trong.

        Tham so:
            cot: mot cot chua so.

        Tra ve:
            Cot kieu so.

        Ngoai le:
            Khong co.
        """
        return pd.to_numeric(cot, errors="coerce")

    def them_nam(self, cot: pd.Series) -> pd.Series:
        """Them nam vao ngay thieu nam, vi du '01-Jan' thanh '01-Jan-2017'.

        Tham so:
            cot: cot ngay dang chuoi.

        Tra ve:
            Cot chuoi da du nam.

        Ngoai le:
            Khong co.
        """
        chuoi = self.lam_sach_chuoi(cot)
        da_co_nam = chuoi.str.contains(str(self.nam), na=False)
        # Giu nguyen o da co nam, o chua co nam thi noi them "-2017"
        return chuoi.where(da_co_nam, chuoi + "-" + str(self.nam))

    # ----- Kiem tra dau vao -----

    @staticmethod
    def nhan_dang(df: pd.DataFrame) -> str:
        """Nhan dang bang (orders, items, holiday) tu ten cot.

        Tham so:
            df: bang du lieu can nhan dang.

        Tra ve:
            Ten bang: 'orders', 'items' hoac 'holiday'.

        Ngoai le:
            BangRongError: khi df khong phai DataFrame hoac bi rong.
            ThieuCotError: khi khong khop bang nao.
        """
        if not isinstance(df, pd.DataFrame) or df.empty:
            raise BangRongError("Bang du lieu dua vao khong hop le hoac bi rong.")
        if "ngay_dat_hang" in df.columns:
            return "orders"
        if "gia_tien" in df.columns:
            return "items"
        if "ten_ngay_le" in df.columns:
            return "holiday"
        raise ThieuCotError("Khong nhan dang duoc bang tu ten cot: " + str(list(df.columns)))

    @staticmethod
    def kiem_tra_cot(df: pd.DataFrame, cot_can: list[str], cot_bat_buoc: list[str]) -> None:
        """Kiem tra df du cot can thiet va cac cot bat buoc khong toan gia tri thieu.

        Tham so:
            df: bang du lieu can kiem tra.
            cot_can: danh sach cot phai co trong bang.
            cot_bat_buoc: danh sach cot khong duoc toan gia tri thieu.

        Tra ve:
            None.

        Ngoai le:
            ThieuCotError: khi thieu it nhat mot cot can thiet.
            DuLieuKhongHopLeError: khi mot cot bat buoc toan gia tri thieu.
        """
        for cot in cot_can:
            if cot not in df.columns:
                raise ThieuCotError("Thieu cot bat buoc: " + cot)
        for cot in cot_bat_buoc:
            if df[cot].isna().all():
                raise DuLieuKhongHopLeError("Cot toan gia tri thieu: " + cot)

    # ----- Lam sach bang items -----

    def lam_sach_items(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang order_items (khong loc nam).

        Tham so:
            df: bang order_items tho.

        Tra ve:
            Bang order_items da lam sach.

        Ngoai le:
            ThieuCotError: khi thieu cot bat buoc.
            DuLieuKhongHopLeError: khi cot bat buoc toan gia tri thieu.
        """
        self.kiem_tra_cot(df, COT_ITEMS, BAT_BUOC_ITEMS)
        kq = df[COT_ITEMS].copy().dropna(how="all")  # 1. bo dong trong
        for cot in ["ma_don_hang", "ma_san_pham", "ma_nguoi_ban"]:
            kq[cot] = self.lam_sach_chuoi(kq[cot])  # 2. id: bo khoang trang
        kq["ngay_giao_cham_nhat"] = self.lam_sach_ngay(kq["ngay_giao_cham_nhat"])  # 3. ngay
        kq["gia_tien"] = self.lam_sach_so(kq["gia_tien"])  # 4. cac cot so
        kq["phi_van_chuyen"] = self.lam_sach_so(kq["phi_van_chuyen"]).fillna(0)
        kq["ma_san_pham_trong_don"] = self.lam_sach_so(kq["ma_san_pham_trong_don"])
        kq = kq.dropna(subset=BAT_BUOC_ITEMS).copy()  # 5. bo dong thieu id hoac gia
        kq["gia_tien"] = kq["gia_tien"].astype(float)  # 6. dat dung kieu
        kq["phi_van_chuyen"] = kq["phi_van_chuyen"].astype(float)
        kq["ma_san_pham_trong_don"] = kq["ma_san_pham_trong_don"].astype(int)
        kq = kq[kq["gia_tien"] >= 0]  # 7. bo dong co gia am
        kq = kq[kq["phi_van_chuyen"] >= 0]
        return kq.drop_duplicates().reset_index(drop=True)  # 8. bo dong trung

    # ----- Lam sach bang orders, holiday va ham lam_sach chinh -----

    def lam_sach_orders(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang orders, chi giu cac don dat hang trong nam chi dinh.

        Tham so:
            df: bang orders tho.

        Tra ve:
            Bang orders da lam sach.

        Ngoai le:
            ThieuCotError: khi thieu cot bat buoc.
            DuLieuKhongHopLeError: khi cot bat buoc toan gia tri thieu.
        """
        self.kiem_tra_cot(df, COT_ORDERS, BAT_BUOC_ORDERS)
        kq = df[COT_ORDERS].copy().dropna(how="all")  # 1. bo dong trong
        kq["ma_don_hang"] = self.lam_sach_chuoi(kq["ma_don_hang"])  # 2. cac cot chu
        kq["ma_khach_hang"] = self.lam_sach_chuoi(kq["ma_khach_hang"])
        kq["trang_thai"] = self.lam_sach_chuoi(kq["trang_thai"], viet_thuong=True)
        for cot in COT_NGAY_ORDERS:
            kq[cot] = self.lam_sach_ngay(kq[cot])  # 3. 5 cot ngay
        kq = kq.dropna(subset=BAT_BUOC_ORDERS)  # 4. bo dong thieu ma don hoac ngay dat
        kq = kq[kq["ngay_dat_hang"].dt.year == self.nam]  # 5. chi giu nam 2017
        return kq.drop_duplicates(subset=["ma_don_hang"]).reset_index(drop=True)  # 6. bo trung

    def lam_sach_holiday(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang ngay le, chi giu cac ngay thuoc nam chi dinh.

        Tham so:
            df: bang holiday tho.

        Tra ve:
            Bang holiday da lam sach, sap xep theo ngay tang dan.

        Ngoai le:
            ThieuCotError: khi thieu cot bat buoc.
            DuLieuKhongHopLeError: khi cot bat buoc toan gia tri thieu.
        """
        self.kiem_tra_cot(df, COT_HOLIDAY, BAT_BUOC_HOLIDAY)
        kq = df[COT_HOLIDAY].copy().dropna(how="all")  # 1. bo dong trong
        kq["ngay_trong_tuan"] = self.lam_sach_chuoi(kq["ngay_trong_tuan"])  # 2. cac cot chu
        kq["ten_ngay_le"] = self.lam_sach_chuoi(kq["ten_ngay_le"])
        kq["loai_ngay_le"] = self.lam_sach_chuoi(kq["loai_ngay_le"], viet_thuong=True)
        kq["ngay"] = self.lam_sach_ngay(self.them_nam(kq["ngay"]))  # 3. them nam, doi sang ngay
        kq = kq.dropna(subset=BAT_BUOC_HOLIDAY)  # 4. bo dong co ngay sai
        kq = kq[kq["ngay"].dt.year == self.nam]  # 5. chi giu nam 2017
        kq = kq.drop_duplicates().sort_values("ngay")  # 6. bo trung, sap xep theo ngay
        return kq.reset_index(drop=True)

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang du lieu, tra ve ban moi (khong sua df dau vao).

        Tham so:
            df: bang du lieu tho (da doi ten cot o nap.py).

        Tra ve:
            Bang da lam sach, index duoc danh lai tu 0.

        Ngoai le:
            BangRongError: khi df rong.
            ThieuCotError: khi thieu cot bat buoc.
            DuLieuKhongHopLeError: khi cot bat buoc toan gia tri thieu.
        """
        ten_bang = self.nhan_dang(df)
        if ten_bang == "orders":
            kq = self.lam_sach_orders(df)
        elif ten_bang == "items":
            kq = self.lam_sach_items(df)
        else:
            kq = self.lam_sach_holiday(df)
        self._dataframe = kq
        return self.dataframe

    def __call__(self, df: pd.DataFrame) -> pd.DataFrame:
        """Cho phep goi doi tuong nhu ham, tuong duong lam_sach(df).

        Tham so:
            df: bang du lieu tho can lam sach.

        Tra ve:
            Ban sao DataFrame da duoc lam sach.

        Ngoai le:
            BangRongError: khi df rong hoac khong phai DataFrame.
            ThieuCotError: khi thieu cot bat buoc.
            DuLieuKhongHopLeError: khi cot bat buoc toan gia tri thieu.
        """
        return self.lam_sach(df)