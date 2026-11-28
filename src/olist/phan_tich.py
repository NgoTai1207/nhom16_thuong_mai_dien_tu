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
            LoiPhanTich: khi bang rong, thieu cot bat buoc hoac cot toan gia tri thieu.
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
        la_ngay_thuong = (chuoi_le == "") | (chuoi_le == "Ngay thuong")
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

    def tinh_tong_quan_theo_ngay(self) -> dict[str, float | int]:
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
    print(repr(bo_pt))
    print("Tong quan theo ngay:", bo_pt.tinh_tong_quan_theo_ngay())

    for ten_ca, bang_loi in [
        ("bang rong", pd.DataFrame()),
        ("thieu cot", du_lieu_mau.drop(columns=["ten_ngay_le"])),
        ("cot toan NaN", du_lieu_mau.assign(tong_tien=None)),
    ]:
        try:
            BoPhanTich(bang_loi)
        except LoiPhanTich as err:
            print(f"[OK - {ten_ca}] {err}")
