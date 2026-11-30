from __future__ import annotations

import pandas as pd


class LoiPhanTich(Exception):
    """Ngoai le phat sinh khi du lieu dau vao cho phan tich khong hop le."""


class BoPhanTich:
    """Lop phan tich du lieu don hang theo thoi gian va ngay le.

    Thuoc tinh:
        _df: bang du lieu don hang da lam sach va bo sung cot phu tro.
    """

    COT_BAT_BUOC = ("ma_don_hang", "trang_thai", "ngay_dat_hang", "tong_tien", "ten_ngay_le")

    def __init__(self, df: pd.DataFrame) -> None:
        """Khoi tao doi tuong phan tich tu bang du lieu da lam sach.

        Tham so:
            df: bang du lieu don hang da lam sach va hop nhat.

        Tra ve:
            None.

        Ngoai le:
            LoiPhanTich: khi bang rong, thieu cot bat buoc hoac cot thieu gia tri toan bo.
        """
        self._kiem_tra_du_lieu(df)
        self._df = self._chuan_bi_cot_phu_tro(df)

    def _kiem_tra_du_lieu(self, df: pd.DataFrame) -> None:
        """Kiem tra tinh hop le cua DataFrame dau vao.

        Tham so:
            df: bang du lieu can kiem tra.

        Tra ve:
            None.

        Ngoai le:
            LoiPhanTich: khi du lieu khong phai DataFrame, rong hoac thieu cot.
        """
        if not isinstance(df, pd.DataFrame) or df.empty:
            raise LoiPhanTich("Bang du lieu phan tich khong duoc rong.")
        thieu = [cot for cot in self.COT_BAT_BUOC if cot not in df.columns]
        if thieu:
            raise LoiPhanTich(f"Thieu cot bat buoc: {', '.join(thieu)}.")
        cot_rong = [cot for cot in self.COT_BAT_BUOC if df[cot].isna().all()]
        if cot_rong:
            raise LoiPhanTich(f"Cot toan gia tri thieu: {', '.join(cot_rong)}.")

    def _chuan_bi_cot_phu_tro(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tao ban sao va bo sung cac cot phuc vu thong ke.

        Tham so:
            df: bang du lieu hop le ban dau.

        Tra ve:
            Bang du lieu moi co them cot ngay, thang va loai_ngay.
        """
        ban_sao = df.copy()
        thoi_gian = pd.to_datetime(ban_sao["ngay_dat_hang"], errors="coerce")
        if thoi_gian.isna().any():
            raise LoiPhanTich("Cot ngay_dat_hang chua gia tri ngay khong hop le.")
        ban_sao["ngay"] = thoi_gian.dt.date
        ban_sao["thang"] = thoi_gian.dt.to_period("M").astype(str)
        chuoi_le = ban_sao["ten_ngay_le"].fillna("").astype(str).str.strip()
        la_ngay_thuong = chuoi_le.isin(["", "Ngay thuong", "-"])
        ban_sao["loai_ngay"] = la_ngay_thuong.map({True: "Ngay thuong", False: "Ngay le"})
        return ban_sao

    @property
    def df(self) -> pd.DataFrame:
        """Tra ve ban sao bang du lieu dang duoc phan tich.

        Tham so:
            Khong co.

        Tra ve:
            Ban sao DataFrame da chuan bi cot phu tro.
        """
        return self._df.copy()

    @property
    def so_ngay_quan_sat(self) -> int:
        """Tra ve tong so ngay co phat sinh don hang trong tap du lieu.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen bieu thi so ngay duy nhat.
        """
        return int(self._df["ngay"].nunique())

    def __len__(self) -> int:
        """Tra ve tong so dong du lieu trong bang phan tich.

        Tham so:
            Khong co.

        Tra ve:
            So dong cua bang du lieu.
        """
        return len(self._df)

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta tom tat trang thai doi tuong BoPhanTich.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi bieu dien doi tuong gom so dong va so ngay quan sat.
        """
        return f"BoPhanTich(so_dong={len(self)}, so_ngay={self.so_ngay_quan_sat})"

    def tinh_tong_hop_theo_ngay(self) -> dict[str, float | int]:
        """Tinh tong so don, tong doanh thu delivered va trung binh theo ngay.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien gom tong_don_hang, tong_doanh_thu, so_ngay,
            don_trung_binh_ngay va doanh_thu_trung_binh_ngay.
        """
        don_thanh_cong = self._df[self._df["trang_thai"] == "delivered"]
        tong_don = int(self._df["ma_don_hang"].nunique())
        tong_doanh_thu = float(don_thanh_cong["tong_tien"].sum())
        so_ngay = self.so_ngay_quan_sat
        return {
            "tong_don_hang": tong_don,
            "tong_doanh_thu": round(tong_doanh_thu, 2),
            "so_ngay": so_ngay,
            "don_trung_binh_ngay": round(tong_don / so_ngay, 2),
            "doanh_thu_trung_binh_ngay": round(tong_doanh_thu / so_ngay, 2),
        }

    def thong_ke_theo_thang(self) -> pd.DataFrame:
        """Tong hop so don hang va doanh thu delivered theo tung thang.

        Tham so:
            Khong co.

        Tra ve:
            Bang DataFrame gom cac cot thang, so_don_hang, so_don_thanh_cong,
            doanh_thu va gia_tri_trung_binh_don.
        """
        tong_don = (
            self._df.groupby("thang", as_index=False)["ma_don_hang"]
            .nunique()
            .rename(columns={"ma_don_hang": "so_don_hang"})
        )
        don_giao = self._df[self._df["trang_thai"] == "delivered"]
        chi_so_giao = (
            don_giao.groupby("thang", as_index=False)
            .agg(
                so_don_thanh_cong=("ma_don_hang", "nunique"),
                doanh_thu=("tong_tien", "sum"),
            )
        )
        ket_qua = pd.merge(tong_don, chi_so_giao, on="thang", how="left")
        ket_qua["so_don_thanh_cong"] = ket_qua["so_don_thanh_cong"].fillna(0).astype(int)
        ket_qua["doanh_thu"] = ket_qua["doanh_thu"].fillna(0.0).round(2)
        don_hop_le = ket_qua["so_don_thanh_cong"].replace(0, pd.NA)
        ket_qua["gia_tri_trung_binh_don"] = (
            (ket_qua["doanh_thu"] / don_hop_le).fillna(0.0).astype(float).round(2)
        )
        return ket_qua.sort_values("thang").reset_index(drop=True)

    def so_sanh_ngay_le_va_ngay_thuong(self) -> pd.DataFrame:
        """So sanh so don va doanh thu trung binh ngay giua ngay le va ngay thuong.

        Tham so:
            Khong co.

        Tra ve:
            Bang DataFrame gom loai_ngay, so_ngay, so_don_hang, doanh_thu,
            don_trung_binh_ngay va doanh_thu_trung_binh_ngay.
        """
        chung_theo_loai = (
            self._df.groupby("loai_ngay", as_index=False)
            .agg(
                so_ngay=("ngay", "nunique"),
                so_don_hang=("ma_don_hang", "nunique"),
            )
        )
        don_giao = self._df[self._df["trang_thai"] == "delivered"]
        doanh_thu_loai = (
            don_giao.groupby("loai_ngay", as_index=False)["tong_tien"]
            .sum()
            .rename(columns={"tong_tien": "doanh_thu"})
        )
        ket_qua = pd.merge(chung_theo_loai, doanh_thu_loai, on="loai_ngay", how="left")
        ket_qua["doanh_thu"] = ket_qua["doanh_thu"].fillna(0.0).round(2)
        ket_qua["don_trung_binh_ngay"] = (
            ket_qua["so_don_hang"] / ket_qua["so_ngay"]
        ).round(2)
        ket_qua["doanh_thu_trung_binh_ngay"] = (
            ket_qua["doanh_thu"] / ket_qua["so_ngay"]
        ).round(2)
        return ket_qua.sort_values("loai_ngay").reset_index(drop=True)

    def thong_ke_theo_tung_ngay_le(self) -> pd.DataFrame:
        """Thong ke so don hang va doanh thu delivered theo tung dip ngay le.

        Tham so:
            Khong co.

        Tra ve:
            Bang DataFrame gom ten_ngay_le, so_ngay, so_don_hang, doanh_thu,
            don_trung_binh_ngay va doanh_thu_trung_binh_ngay.
        """
        cot_ket_qua = [
            "ten_ngay_le",
            "so_ngay",
            "so_don_hang",
            "doanh_thu",
            "don_trung_binh_ngay",
            "doanh_thu_trung_binh_ngay",
        ]
        du_lieu_le = self._df[self._df["loai_ngay"] == "Ngay le"]
        if du_lieu_le.empty:
            return pd.DataFrame(columns=cot_ket_qua)
        chung_le = (
            du_lieu_le.groupby("ten_ngay_le", as_index=False)
            .agg(
                so_ngay=("ngay", "nunique"),
                so_don_hang=("ma_don_hang", "nunique"),
            )
        )
        don_giao_le = du_lieu_le[du_lieu_le["trang_thai"] == "delivered"]
        doanh_thu_le = (
            don_giao_le.groupby("ten_ngay_le", as_index=False)["tong_tien"]
            .sum()
            .rename(columns={"tong_tien": "doanh_thu"})
        )
        ket_qua = pd.merge(chung_le, doanh_thu_le, on="ten_ngay_le", how="left")
        ket_qua["doanh_thu"] = ket_qua["doanh_thu"].fillna(0.0).round(2)
        ket_qua["don_trung_binh_ngay"] = (
            ket_qua["so_don_hang"] / ket_qua["so_ngay"]
        ).round(2)
        ket_qua["doanh_thu_trung_binh_ngay"] = (
            ket_qua["doanh_thu"] / ket_qua["so_ngay"]
        ).round(2)
        return ket_qua.sort_values(
            by=["doanh_thu_trung_binh_ngay", "ten_ngay_le"],
            ascending=[False, True],
        ).reset_index(drop=True)

    def phan_tich_trang_thai_don(self) -> pd.DataFrame:
        """Thong ke so luong va ty le phan tram don hang theo tung trang thai.

        Tham so:
            Khong co.

        Tra ve:
            Bang DataFrame gom trang_thai, so_don_hang va ty_le_phan_tram.
        """
        ket_qua = (
            self._df.groupby("trang_thai", as_index=False)["ma_don_hang"]
            .nunique()
            .rename(columns={"ma_don_hang": "so_don_hang"})
        )
        tong_don = int(ket_qua["so_don_hang"].sum())
        ket_qua["ty_le_phan_tram"] = (
            ket_qua["so_don_hang"] / tong_don * 100
        ).round(2)
        return ket_qua.sort_values(
            by=["so_don_hang", "trang_thai"],
            ascending=[False, True],
        ).reset_index(drop=True)

    def loc_ngay_cao_diem(self, top_n: int = 5) -> pd.DataFrame:
        """Loc danh sach cac ngay co doanh thu delivered cao nhat.

        Tham so:
            top_n: so luong ngay cao diem can lay (mac dinh 5).

        Tra ve:
            Bang DataFrame gom ngay, loai_ngay, ten_ngay_le, so_don_hang va doanh_thu.

        Ngoai le:
            LoiPhanTich: khi top_n khong phai so nguyen duong.
        """
        if isinstance(top_n, bool) or not isinstance(top_n, int) or top_n <= 0:
            raise LoiPhanTich("Tham so top_n phai la so nguyen duong.")
        don_theo_ngay = (
            self._df.groupby(["ngay", "loai_ngay", "ten_ngay_le"], as_index=False)[
                "ma_don_hang"
            ]
            .nunique()
            .rename(columns={"ma_don_hang": "so_don_hang"})
        )
        don_giao = self._df[self._df["trang_thai"] == "delivered"]
        doanh_thu_ngay = (
            don_giao.groupby("ngay", as_index=False)["tong_tien"]
            .sum()
            .rename(columns={"tong_tien": "doanh_thu"})
        )
        ket_qua = pd.merge(don_theo_ngay, doanh_thu_ngay, on="ngay", how="left")
        ket_qua["doanh_thu"] = ket_qua["doanh_thu"].fillna(0.0).round(2)
        ket_qua.loc[ket_qua["loai_ngay"] == "Ngay thuong", "ten_ngay_le"] = "-"
        ket_qua = ket_qua.sort_values(
            by=["doanh_thu", "so_don_hang", "ngay"],
            ascending=[False, False, True],
        )
        return ket_qua.head(top_n).reset_index(drop=True)

    def tong_hop(self) -> dict[str, dict[str, float | int] | pd.DataFrame]:
        """Tong hop toan bo ket qua thong ke chinh phuc vu bao cao va ve bieu do.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien chua tong_quan, theo_thang, so_sanh_ngay_le,
            chi_tiet_ngay_le, trang_thai_don va ngay_cao_diem.
        """
        return {
            "tong_quan": self.tinh_tong_hop_theo_ngay(),
            "theo_thang": self.thong_ke_theo_thang(),
            "so_sanh_ngay_le": self.so_sanh_ngay_le_va_ngay_thuong(),
            "chi_tiet_ngay_le": self.thong_ke_theo_tung_ngay_le(),
            "trang_thai_don": self.phan_tich_trang_thai_don(),
            "ngay_cao_diem": self.loc_ngay_cao_diem(),
        }


if __name__ == "__main__":
    du_lieu_mau = pd.DataFrame({
        "ma_don_hang": ["DH01", "DH01", "DH02", "DH03", "DH04"],
        "trang_thai": ["delivered", "delivered", "canceled", "delivered", "delivered"],
        "ngay_dat_hang": ["2017-01-05", "2017-01-05", "2017-01-05", "2017-02-24", "2017-02-24"],
        "tong_tien": [60.0, 40.0, 250.0, 150.0, 50.0],
        "ten_ngay_le": [
            "Ngay thuong",
            "Ngay thuong",
            "Ngay thuong",
            "Carnival Friday",
            "Carnival Friday",
        ],
    })
    bo_pt = BoPhanTich(du_lieu_mau)
    ket_qua_tong_hop = bo_pt.tong_hop()
    print(repr(bo_pt))
    print("Tong hop theo ngay:", ket_qua_tong_hop["tong_quan"])
    print("\nThong ke theo thang:")
    print(ket_qua_tong_hop["theo_thang"])
    print("\nSo sanh ngay le va ngay thuong:")
    print(ket_qua_tong_hop["so_sanh_ngay_le"])
    print("\nChi tiet tung ngay le:")
    print(ket_qua_tong_hop["chi_tiet_ngay_le"])
    print("\nPhan tich trang thai don:")
    print(ket_qua_tong_hop["trang_thai_don"])
    print("\nTop ngay cao diem:")
    print(ket_qua_tong_hop["ngay_cao_diem"])

    for ten_ca, bang_loi in [
        ("bang rong", pd.DataFrame()),
        ("thieu cot", du_lieu_mau.drop(columns=["ten_ngay_le"])),
        ("cot bi thieu gia tri toan bo", du_lieu_mau.assign(tong_tien=None)),
    ]:
        try:
            BoPhanTich(bang_loi)
        except LoiPhanTich as err:
            print(f"[Danh dau - {ten_ca}] {err}")

    try:
        bo_pt.loc_ngay_cao_diem(0)
    except LoiPhanTich as err:
        print(f"[Danh dau - top_n<=0] {err}")




        