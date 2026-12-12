"""Lam sach du lieu 3 bang (orders, order_items, holiday) bang lop BoLamSach."""

import pandas as pd

try:
    from . import nap, cau_hinh
    from .ngoai_le import LoiLamSach
except ImportError:
    import nap, cau_hinh
    from ngoai_le import LoiLamSach


class BoLamSach:
    """Lam sach DataFrame cua bang orders, items hoac holidays.

    Bang duoc nhan dang qua ten cot. Du lieu dau vao khong bi sua.
    """

    cau_hinh = None
    COT_ORDERS = None
    COT_ITEMS = None
    COT_HOLIDAYS = None

    COT_NGAY_ORDERS = None

    # Cac cot bat buoc: dong thieu mot trong cac cot nay se bi bo
    BAT_BUOC_ORDERS = None
    BAT_BUOC_ITEMS = None
    BAT_BUOC_HOLIDAY = None

    # Cac cot danh muc: duoc doi sang chu thuong de chuan hoa
    COT_DANH_MUC = None
    COT_NGAY_CHUAN_HOA = None
    NAM_PHAN_TICH = None

    @classmethod
    def cai_dat_cau_hinh(cls, cau_hinh: dict) -> None:
        """Cap nhat cau hinh chung cua lop BoLamSach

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

        cls.COT_NGAY_ORDERS = [
            cls.COT_ORDERS[3],
            cls.COT_ORDERS[4],
            cls.COT_ORDERS[5],
            cls.COT_ORDERS[6],
            cls.COT_ORDERS[7],
        ]

        cls.BAT_BUOC_ORDERS = [cls.COT_ORDERS[0], cls.COT_ORDERS[3]]
        cls.BAT_BUOC_ITEMS = [
            cls.COT_ITEMS[0],
            cls.COT_ITEMS[2],
            cls.COT_ITEMS[3],
            cls.COT_ITEMS[1],
            cls.COT_ITEMS[5],
        ]
        cls.BAT_BUOC_HOLIDAY = [cls.COT_HOLIDAYS[0]]
        cls.COT_DANH_MUC = [cls.COT_ORDERS[2], cls.COT_HOLIDAYS[3]]
        cls.COT_NGAY_CHUAN_HOA = cls.COT_NGAY_ORDERS + [
            cls.COT_ITEMS[4],
            cls.COT_HOLIDAYS[0],
        ]

        cls.NAM_PHAN_TICH = cau_hinh["nam_phan_tich"]

    def __init__(self, nam: int = None) -> None:
        """Khoi tao bo lam sach.

        Tham so:
            nam: nam can giu lai (dung cho bang orders va holiday).

        Tra ve:
            None.

        Ngoai le:
            Khong co.
        """
        self.nam = BoLamSach.NAM_PHAN_TICH if nam is None else nam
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
        return pd.to_datetime(cot, format="mixed", errors="coerce").dt.normalize()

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
            Khi df khong phai DataFrame hoac bi rong.
            Khi khong khop bang nao.
        """
        if not isinstance(df, pd.DataFrame) or df.empty:
            raise LoiLamSach("Bang du lieu dua vao khong hop le hoac bi rong.")
        if BoLamSach.COT_ORDERS[3] in df.columns:
            return "orders"
        if BoLamSach.COT_ITEMS[5] in df.columns:
            return "items"
        if BoLamSach.COT_HOLIDAYS[2] in df.columns:
            return "holiday"
        raise LoiLamSach(
            "Khong nhan dang duoc bang tu ten cot: " + str(list(df.columns))
        )

    @staticmethod
    def kiem_tra_cot(
        df: pd.DataFrame, cot_can: list[str], cot_bat_buoc: list[str]
    ) -> None:
        """Kiem tra df du cot can thiet va cac cot bat buoc khong toan gia tri thieu.

        Tham so:
            df: bang du lieu can kiem tra.
            cot_can: danh sach cot phai co trong bang.
            cot_bat_buoc: danh sach cot khong duoc toan gia tri thieu.

        Tra ve:
            None.

        Ngoai le:
            Khi thieu it nhat mot cot can thiet.
            Khi mot cot bat buoc toan gia tri thieu.
        """
        for cot in cot_can:
            if cot not in df.columns:
                raise LoiLamSach("Thieu cot bat buoc: " + cot)
        for cot in cot_bat_buoc:
            if df[cot].isna().all():
                raise LoiLamSach("Cot toan gia tri thieu: " + cot)

    # ----- Lam sach bang items -----

    def lam_sach_items(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang order_items (khong loc nam).

        Tham so:
            df: bang order_items tho.

        Tra ve:
            Bang order_items da lam sach.

        Ngoai le:
            Khi thieu cot bat buoc.
            Khi cot bat buoc toan gia tri thieu.
        """
        self.kiem_tra_cot(df, BoLamSach.COT_ITEMS, BoLamSach.BAT_BUOC_ITEMS)
        kq = df[BoLamSach.COT_ITEMS].copy().dropna(how="all")  # 1. bo dong trong
        for cot in [
            BoLamSach.COT_ITEMS[0],
            BoLamSach.COT_ITEMS[2],
            BoLamSach.COT_ITEMS[3],
        ]:
            kq[cot] = self.lam_sach_chuoi(kq[cot])  # 2. id: bo khoang trang
        kq[BoLamSach.COT_ITEMS[4]] = self.lam_sach_ngay(
            kq[BoLamSach.COT_ITEMS[4]]
        )  # 3. ngay
        kq[BoLamSach.COT_ITEMS[5]] = self.lam_sach_so(
            kq[BoLamSach.COT_ITEMS[5]]
        )  # 4. cac cot so
        kq[BoLamSach.COT_ITEMS[6]] = self.lam_sach_so(
            kq[BoLamSach.COT_ITEMS[6]]
        ).fillna(0)
        kq[BoLamSach.COT_ITEMS[1]] = self.lam_sach_so(kq[BoLamSach.COT_ITEMS[1]])
        self.kiem_tra_cot(
            kq, [], BoLamSach.BAT_BUOC_ITEMS
        )  # 5. kiem tra lai sau khi ep kieu
        kq = kq.dropna(
            subset=BoLamSach.BAT_BUOC_ITEMS
        ).copy()  # 6. bo dong thieu id hoac gia
        kq[BoLamSach.COT_ITEMS[5]] = kq[BoLamSach.COT_ITEMS[5]].astype(
            float
        )  # 7. dat dung kieu
        kq[BoLamSach.COT_ITEMS[6]] = kq[BoLamSach.COT_ITEMS[6]].astype(float)
        kq[BoLamSach.COT_ITEMS[1]] = kq[BoLamSach.COT_ITEMS[1]].astype(int)
        kq = kq[kq[BoLamSach.COT_ITEMS[5]] >= 0]  # 8. bo dong co gia am
        kq = kq[kq[BoLamSach.COT_ITEMS[6]] >= 0]
        return kq.drop_duplicates().reset_index(drop=True)  # 9. bo dong trung

    # ----- Lam sach bang orders, holiday va ham lam_sach chinh -----

    def lam_sach_orders(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang orders, chi giu cac don dat hang trong nam chi dinh.

        Tham so:
            df: bang orders tho.

        Tra ve:
            Bang orders da lam sach.

        Ngoai le:
            Khi thieu cot bat buoc.
            Khi cot bat buoc toan gia tri thieu.
        """
        self.kiem_tra_cot(df, BoLamSach.COT_ORDERS, BoLamSach.BAT_BUOC_ORDERS)
        kq = df[BoLamSach.COT_ORDERS].copy().dropna(how="all")  # 1. bo dong trong
        kq[BoLamSach.COT_ORDERS[0]] = self.lam_sach_chuoi(
            kq[BoLamSach.COT_ORDERS[0]]
        )  # 2. cac cot chu
        kq[BoLamSach.COT_ORDERS[1]] = self.lam_sach_chuoi(kq[BoLamSach.COT_ORDERS[1]])
        kq[BoLamSach.COT_ORDERS[2]] = self.lam_sach_chuoi(
            kq[BoLamSach.COT_ORDERS[2]], viet_thuong=True
        )
        for cot in BoLamSach.COT_NGAY_ORDERS:
            kq[cot] = self.lam_sach_ngay(kq[cot])  # 3. 5 cot ngay
        self.kiem_tra_cot(
            kq, [], BoLamSach.BAT_BUOC_ORDERS
        )  # 4. kiem tra lai sau khi ep kieu
        kq = kq.dropna(
            subset=BoLamSach.BAT_BUOC_ORDERS
        )  # 5. bo dong thieu ma don hoac ngay dat
        kq = kq[kq[BoLamSach.COT_ORDERS[3]].dt.year == self.nam]  # 6. chi giu nam 2017
        return kq.drop_duplicates(subset=[BoLamSach.COT_ORDERS[0]]).reset_index(
            drop=True
        )  # 7. bo trung

    def lam_sach_holiday(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang ngay le, chi giu cac ngay thuoc nam chi dinh.

        Tham so:
            df: bang holiday tho.

        Tra ve:
            Bang holiday da lam sach, sap xep theo ngay tang dan.

        Ngoai le:
            khi thieu cot bat buoc.
            khi cot bat buoc toan gia tri thieu.
        """
        self.kiem_tra_cot(df, BoLamSach.COT_HOLIDAYS, BoLamSach.BAT_BUOC_HOLIDAY)
        kq = df[BoLamSach.COT_HOLIDAYS].copy().dropna(how="all")  # 1. bo dong trong
        kq[BoLamSach.COT_HOLIDAYS[1]] = self.lam_sach_chuoi(
            kq[BoLamSach.COT_HOLIDAYS[1]]
        )  # 2. cac cot chu
        kq[BoLamSach.COT_HOLIDAYS[2]] = self.lam_sach_chuoi(
            kq[BoLamSach.COT_HOLIDAYS[2]]
        )
        kq[BoLamSach.COT_HOLIDAYS[3]] = self.lam_sach_chuoi(
            kq[BoLamSach.COT_HOLIDAYS[3]], viet_thuong=True
        )
        kq[BoLamSach.COT_HOLIDAYS[0]] = self.lam_sach_ngay(
            self.them_nam(kq[BoLamSach.COT_HOLIDAYS[0]])
        )  # 3. them nam, doi sang ngay
        self.kiem_tra_cot(
            kq, [], BoLamSach.BAT_BUOC_HOLIDAY
        )  # 4. kiem tra lai sau khi ep kieu
        kq = kq.dropna(subset=BoLamSach.BAT_BUOC_HOLIDAY)  # 5. bo dong co ngay sai
        kq = kq[
            kq[BoLamSach.COT_HOLIDAYS[0]].dt.year == self.nam
        ]  # 6. chi giu nam 2017
        kq = kq.drop_duplicates().sort_values(
            BoLamSach.COT_HOLIDAYS[0]
        )  # 7. bo trung, sap xep theo ngay
        return kq.reset_index(drop=True)

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang du lieu, tra ve ban moi (khong sua df dau vao).

        Tham so:
            df: bang du lieu tho (da doi ten cot o nap.py).

        Tra ve:
            Bang da lam sach, index duoc danh lai tu 0.

        Ngoai le:
            khi df rong.
            khi thieu cot bat buoc.
            khi cot bat buoc toan gia tri thieu.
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
            khi df rong hoac khong phai DataFrame.
            khi thieu cot bat buoc.
            khi cot bat buoc toan gia tri thieu.
        """
        return self.lam_sach(df)

    # ----- Thong ke -----

    @staticmethod
    def la_ngay_hoac_so(cot: pd.Series) -> bool:
        """Kiem tra cot co phai kieu ngay hoac kieu so khong."""
        la_ngay = pd.api.types.is_datetime64_any_dtype(cot)
        la_so = pd.api.types.is_numeric_dtype(cot)
        return la_ngay or la_so

    def dem_kieu_sai(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> int:
        """Dem o khac thieu o cac cot luc dau chua phai ngay/so, sau lam sach thanh ngay/so."""
        dem = 0
        for cot in sau.columns:
            luc_dau_dung = self.la_ngay_hoac_so(truoc[cot])
            bay_gio_dung = self.la_ngay_hoac_so(sau[cot])
            if bay_gio_dung and not luc_dau_dung:
                dem += int(truoc[cot].notna().sum())
        return dem

    def dem_chuoi_bi_doi(self, truoc: pd.DataFrame) -> int:
        """Dem so o danh muc bi doi chu thuong va o ngay duoc chuan hoa ve yyyy-mm-dd."""
        dem = 0
        # 1. Chi dem cac cot chuoi thong thuong va cot danh muc (bo qua cot ngay)
        for cot in truoc.columns:
            if self.la_ngay_hoac_so(truoc[cot]) or cot in BoLamSach.COT_NGAY_CHUAN_HOA:
                continue
            goc = truoc[cot].astype("string")
            sach = goc.str.strip()
            if cot in BoLamSach.COT_DANH_MUC:
                sach = sach.str.lower()
            dem += int((goc.notna() & (goc != sach)).sum())

        # 2. Dem rieng cac o ngay thuc su bi thay doi dinh dang sang yyyy-mm-dd
        for cot in BoLamSach.COT_NGAY_CHUAN_HOA:
            if cot in truoc.columns:
                goc = truoc[cot].astype("string")
                cot_ngay = (
                    self.them_nam(truoc[cot])
                    if cot == BoLamSach.COT_HOLIDAYS[0]
                    else truoc[cot]
                )
                ngay_sach = self.lam_sach_ngay(cot_ngay)
                dinh_dang_chuan = ngay_sach.dt.strftime("%Y-%m-%d").astype("string")
                dem += int((ngay_sach.notna() & (goc != dinh_dang_chuan)).sum())
        return dem

    def thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Thong ke so loi du lieu da xu ly giua bang truoc va bang sau lam sach.

        Dinh nghia bon khoa:
            gia_tri_thieu: so o thieu cua truoc tru so o thieu con lai o sau (>= 0).
            ban_ghi_trung: so dong trung cua truoc tru so dong trung cua sau.
            kieu_sai: so o khac thieu o cac cot phai doi sang ngay/so.
            danh_muc_chuan_hoa: so o chuoi da cat khoang trang, viet thuong danh muc
                hoac chuan hoa ngay ve yyyy-mm-dd.

        Tham so:
            truoc: bang truoc khi lam sach.
            sau: bang sau khi lam sach.

        Tra ve:
            Tu dien dung 4 khoa, moi khoa la mot so nguyen.

        Ngoai le:
            khi truoc rong hoac sau khong phai DataFrame.
            khi khong nhan dang duoc bang.
        """
        self.nhan_dang(truoc)
        khoa = None  # bang orders xet trung theo ma don hang, bang khac xet ca dong
        if BoLamSach.COT_ORDERS[3] in truoc.columns:
            khoa = [BoLamSach.COT_ORDERS[0]]
        thieu_truoc = int(truoc.isna().sum().sum())
        trung_truoc = int(truoc.duplicated(subset=khoa).sum())
        thieu_sau = 0
        trung_sau = 0
        if not isinstance(sau, pd.DataFrame):
            raise BangRongError("Bang sau lam sach khong phai DataFrame.")
        if not sau.empty:
            thieu_sau = int(sau.isna().sum().sum())
            trung_sau = int(sau.duplicated(subset=khoa).sum())
        return {
            "gia_tri_thieu": max(0, thieu_truoc - thieu_sau),
            "ban_ghi_trung": max(0, trung_truoc - trung_sau),
            "kieu_sai": self.dem_kieu_sai(truoc, sau),
            "danh_muc_chuan_hoa": self.dem_chuoi_bi_doi(truoc),
        }


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach bang du lieu (ham mong, goi BoLamSach).

    Tham so:
        df: bang du lieu tho.

    Tra ve:
        Bang da lam sach.

    Ngoai le:
        khi df rong.
        khi thieu cot bat buoc.
        khi cot bat buoc toan gia tri thieu.
    """
    return BoLamSach()(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thong ke loi du lieu da xu ly (ham mong, goi BoLamSach).

    Tham so:
        truoc: bang truoc khi lam sach.
        sau: bang sau khi lam sach.

    Tra ve:
        Tu dien 4 khoa: gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.

    Ngoai le:
        BangRongError: khi truoc rong.
        ThieuCotError: khi khong nhan dang duoc bang.
    """
    return BoLamSach().thong_ke(truoc, sau)


if __name__ == "__main__":
    cau_hinh_chung = cau_hinh.doc_cau_hinh("cau_hinh.yaml")
    nap.NguonOrder.cai_dat_cau_hinh(cau_hinh_chung)
    nap.NguonOrderItem.cai_dat_cau_hinh(cau_hinh_chung)
    nap.NguonHoliday.cai_dat_cau_hinh(cau_hinh_chung)
    BoLamSach.cai_dat_cau_hinh(cau_hinh_chung)
    mau_orders = pd.DataFrame(
        [
            [
                "o1",
                "c1",
                " DELIVERED ",
                "2017-01-05 10:00:00",
                None,
                None,
                None,
                "2017-03-03",
            ],
            [
                "o1",
                "c1",
                " DELIVERED ",
                "2017-01-05 10:00:00",
                None,
                None,
                None,
                "2017-03-03",
            ],
            [
                "o2",
                "c2",
                "SHIPPED",
                "2016-12-20 08:30:00",
                None,
                None,
                None,
                "2017-01-05",
            ],
        ],
        columns=BoLamSach.COT_ORDERS,
    )
    orders_sach = lam_sach(mau_orders)
    print("Bang orders sau lam sach:")
    print(orders_sach)
    print("Thong ke:", thong_ke_lam_sach(mau_orders, orders_sach))

    mau_holiday = pd.DataFrame(
        [
            ["01-Jan", "Sunday", "New Year ", "National Holiday"],
            ["25-Dec", "Monday", "Christmas", "National Holiday"],
        ],
        columns=BoLamSach.COT_HOLIDAYS,
    )
    holiday_sach = lam_sach(mau_holiday)
    print("\nBang holiday sau lam sach:")
    print(holiday_sach)
    print("Thong ke:", thong_ke_lam_sach(mau_holiday, holiday_sach))

    du_lieu_orders = nap.nap_du_lieu(cau_hinh_chung["duong_dan"]["data_orders"])
    lam_sach(du_lieu_orders).to_csv("data/interim/orders_clean.csv", index=False)
    du_lieu_items = nap.nap_du_lieu(cau_hinh_chung["duong_dan"]["data_items"])
    lam_sach(du_lieu_items).to_csv("data/interim/order_items_clean.csv", index=False)
    du_lieu_holidays = nap.nap_du_lieu(cau_hinh_chung["duong_dan"]["data_holidays"])
    lam_sach(du_lieu_holidays).to_csv("data/interim/holidays_clean.csv", index=False)
