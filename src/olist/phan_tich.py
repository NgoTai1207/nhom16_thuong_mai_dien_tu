from __future__ import annotations

from pathlib import Path

import pandas as pd

try:
    from olist.cau_hinh import doc_cau_hinh
    from olist.ngoai_le import LoiPhanTich
except ImportError:
    from cau_hinh import doc_cau_hinh
    from ngoai_le import LoiPhanTich


class BoPhanTich:
    """Lop phan tich du lieu don hang Olist nam 2017 theo ngay le va ngay thuong.

    Thuoc tinh:
        _df: bang du lieu don hang da lam sach va bo sung cot phu tro.
    """

    COT_BAT_BUOC = None
    TRANG_THAI_DOANH_THU = None

    @classmethod
    def cai_dat_cau_hinh(cls, cau_hinh: dict | None) -> None:
        """Cap nhat cau hinh chung cua lop BoPhanTich.

        Tham so:
            cau_hinh: tu dien cau hinh cua do an.

        Tra ve:
            None.

        Ngoai le:
            Khong co.
        """
        if not cau_hinh:
            return
        if "cac_cot_sau_ket_hop" in cau_hinh:
            cls.COT_BAT_BUOC = cau_hinh["cac_cot_sau_ket_hop"]
        if "trang_thai_doanh_thu" in cau_hinh:
            cls.TRANG_THAI_DOANH_THU = cau_hinh["trang_thai_doanh_thu"]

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
        """Tao ban sao va bo sung cac cot ngay, thang, loai_ngay.

        Tham so:
            df: bang du lieu hop le ban dau.

        Tra ve:
            Bang du lieu moi co them cot ngay, thang va loai_ngay.
        """
        ban_sao = df.copy()
        thoi_gian = pd.to_datetime(
            ban_sao[self.COT_BAT_BUOC[2]], format="ISO8601", errors="coerce"
        )
        if thoi_gian.isna().any():
            raise LoiPhanTich("Cot ngay_dat_hang chua gia tri ngay khong hop le.")
        ban_sao["ngay"] = thoi_gian.dt.date
        ban_sao["thang"] = thoi_gian.dt.month
        chuoi_le = ban_sao[self.COT_BAT_BUOC[4]].fillna("").astype(str).str.strip()
        la_ngay_thuong = chuoi_le.isin(["", "Ngay thuong", "-"])
        ban_sao["loai_ngay"] = la_ngay_thuong.map(
            {True: "Ngay thuong", False: "Ngay le"}
        )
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

    @staticmethod
    def tinh_chenh_lech_phan_tram(gia_tri_le: float, gia_tri_thuong: float) -> float:
        """Tinh phan tram chenh lech cua ngay le so voi ngay thuong.

        Tham so:
            gia_tri_le: chi so trung binh cua ngay le.
            gia_tri_thuong: chi so trung binh cua ngay thuong.

        Tra ve:
            Phan tram chenh lech duoc lam tron 2 chu so thap phan.

        Ngoai le:
            LoiPhanTich: khi gia_tri_thuong bang 0.
        """
        if gia_tri_thuong == 0:
            raise LoiPhanTich(
                "Khong the tinh phan tram chenh lech khi ngay thuong bang 0."
            )
        chenh_lech = (gia_tri_le - gia_tri_thuong) / gia_tri_thuong * 100
        return round(float(chenh_lech), 2)

    def _kiem_tra_cot_gom_nhom(self, theo: list[str]) -> None:
        """Kiem tra tinh hop le cua danh sach cot gom nhom.

        Tham so:
            theo: danh sach ten cot can gom nhom.

        Tra ve:
            None.

        Ngoai le:
            LoiPhanTich: khi tham so khong phai danh sach chuoi hop le.
        """
        if (
            not isinstance(theo, list)
            or not theo
            or not all(isinstance(c, str) for c in theo)
        ):
            raise LoiPhanTich("Tham so theo phai la danh sach ten cot khong rong.")
        if len(set(theo)) != len(theo):
            raise LoiPhanTich("Danh sach cot trong theo khong duoc trung lap.")
        thieu = [cot for cot in theo if cot not in self._df.columns]
        if thieu:
            raise LoiPhanTich(f"Cot gom nhom khong ton tai: {', '.join(thieu)}.")

    def tong_hop(self, theo: list[str]) -> pd.DataFrame:
        """Tong hop so don hang va doanh thu theo danh sach cot chi dinh.

        Tham so:
            theo: danh sach ten cot dung de gom nhom du lieu.

        Tra ve:
            Bang DataFrame da tong hop cac chi so don hang va doanh thu.
        """
        self._kiem_tra_cot_gom_nhom(theo)
        chung = self._df.groupby(theo, as_index=False, dropna=False).agg(
            so_ngay=("ngay", "nunique"),
            so_don_hang=(self.COT_BAT_BUOC[0], "nunique"),
        )
        don_giao = self._df[self._df[self.COT_BAT_BUOC[1]] == self.TRANG_THAI_DOANH_THU]
        giao = don_giao.groupby(theo, as_index=False, dropna=False).agg(
            so_don_thanh_cong=(self.COT_BAT_BUOC[0], "nunique"),
            doanh_thu=(self.COT_BAT_BUOC[3], "sum"),
        )
        kq = pd.merge(chung, giao, on=theo, how="left")
        kq["so_don_thanh_cong"] = kq["so_don_thanh_cong"].fillna(0).astype(int)
        kq["doanh_thu"] = kq["doanh_thu"].fillna(0.0).round(2)
        kq["don_trung_binh_ngay"] = (kq["so_don_hang"] / kq["so_ngay"]).round(2)
        kq["doanh_thu_trung_binh_ngay"] = (kq["doanh_thu"] / kq["so_ngay"]).round(2)
        return kq.sort_values(by=theo).reset_index(drop=True)

    def _bang_trung_binh_theo_thang(
        self, cot_chi_so: str, ten_le: str, ten_thuong: str
    ) -> pd.DataFrame:
        """Tao bang doi chieu chi so trung binh ngay le va ngay thuong theo thang.

        Tham so:
            cot_chi_so: ten cot trung binh ngay can trich xuat.
            ten_le: ten cot dau ra cho ngay le.
            ten_thuong: ten cot dau ra cho ngay thuong.

        Tra ve:
            Bang DataFrame gom cot thang, ten_le va ten_thuong.
        """
        bang = self.tong_hop(["thang", "loai_ngay"])
        xoay = bang.pivot(index="thang", columns="loai_ngay", values=cot_chi_so).fillna(
            0.0
        )
        ket_qua = pd.DataFrame({"thang": xoay.index})
        ket_qua[ten_le] = xoay.get("Ngay le", pd.Series(0.0, index=xoay.index)).values
        ket_qua[ten_thuong] = xoay.get(
            "Ngay thuong", pd.Series(0.0, index=xoay.index)
        ).values
        return ket_qua.sort_values("thang").reset_index(drop=True)

    def tra_loi_cau_1(self) -> dict[str, float | int]:
        """Tra loi cau 1: tong don hang, tong doanh thu va trung binh ngay nam 2017.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien chua tong_don_hang, tong_doanh_thu, so_ngay,
            don_trung_binh_ngay va doanh_thu_trung_binh_ngay.
        """
        don_giao = self._df[self._df[self.COT_BAT_BUOC[1]] == self.TRANG_THAI_DOANH_THU]
        tong_don = int(self._df[self.COT_BAT_BUOC[0]].nunique())
        tong_doanh_thu = float(don_giao[self.COT_BAT_BUOC[3]].sum())
        so_ngay = self.so_ngay_quan_sat
        return {
            "tong_don_hang": tong_don,
            "tong_doanh_thu": round(tong_doanh_thu, 2),
            "so_ngay": so_ngay,
            "don_trung_binh_ngay": round(tong_don / so_ngay, 2),
            "doanh_thu_trung_binh_ngay": round(tong_doanh_thu / so_ngay, 2),
        }

    def tra_loi_cau_2(self) -> pd.DataFrame:
        """Tra loi cau 2: so don trung binh ngay le va ngay thuong theo tung thang.

        Tham so:
            Khong co.

        Tra ve:
            Bang DataFrame gom thang, don_trung_binh_ngay_le va don_trung_binh_ngay_thuong.
        """
        return self._bang_trung_binh_theo_thang(
            "don_trung_binh_ngay",
            "don_trung_binh_ngay_le",
            "don_trung_binh_ngay_thuong",
        )

    def tra_loi_cau_3(self) -> pd.DataFrame:
        """Tra loi cau 3: doanh thu trung binh ngay le va ngay thuong theo tung thang.

        Tham so:
            Khong co.

        Tra ve:
            Bang DataFrame gom thang, doanh_thu_trung_binh_ngay_le va
            doanh_thu_trung_binh_ngay_thuong.
        """
        return self._bang_trung_binh_theo_thang(
            "doanh_thu_trung_binh_ngay",
            "doanh_thu_trung_binh_ngay_le",
            "doanh_thu_trung_binh_ngay_thuong",
        )

    def tra_loi_cau_4(self) -> dict[str, object]:
        """Tra loi cau 4: phan tram chenh lech don hang va doanh thu ngay le so voi ngay thuong.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien chua bang_so_sanh, chenh_lech_don_phan_tram va chenh_lech_doanh_thu_phan_tram.
        """
        bang = self.tong_hop(["loai_ngay"]).set_index("loai_ngay")
        if "Ngay le" not in bang.index or "Ngay thuong" not in bang.index:
            raise LoiPhanTich("Du lieu phai co ca ngay le va ngay thuong de so sanh.")
        don_le = float(bang.loc["Ngay le", "don_trung_binh_ngay"])
        don_thuong = float(bang.loc["Ngay thuong", "don_trung_binh_ngay"])
        dt_le = float(bang.loc["Ngay le", "doanh_thu_trung_binh_ngay"])
        dt_thuong = float(bang.loc["Ngay thuong", "doanh_thu_trung_binh_ngay"])
        return {
            "bang_so_sanh": bang.reset_index(),
            "chenh_lech_don_phan_tram": self.tinh_chenh_lech_phan_tram(
                don_le, don_thuong
            ),
            "chenh_lech_doanh_thu_phan_tram": self.tinh_chenh_lech_phan_tram(
                dt_le, dt_thuong
            ),
        }

    def tra_loi_cau_hoi(self) -> dict[str, object]:
        """Tong hop ket qua tra loi day du 4 cau hoi phan tich cua de tai.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien gom cau_1, cau_2, cau_3 va cau_4.
        """
        return {
            "cau_1": self.tra_loi_cau_1(),
            "cau_2": self.tra_loi_cau_2(),
            "cau_3": self.tra_loi_cau_3(),
            "cau_4": self.tra_loi_cau_4(),
        }


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop du lieu don hang theo danh sach cot chi dinh.

    Tham so:
        df: bang du lieu don hang da lam sach.
        theo: danh sach ten cot dung de gom nhom.

    Tra ve:
        Bang DataFrame da tong hop theo cac cot trong theo.
    """
    bo_phan_tich = BoPhanTich(df)
    return bo_phan_tich.tong_hop(theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi 4 cau hoi phan tich chinh tu bang du lieu don hang da lam sach.

    Tham so:
        df: bang du lieu don hang da lam sach.

    Tra ve:
        Tu dien chua ket qua tra loi 4 cau hoi phan tich.
    """
    bo_phan_tich = BoPhanTich(df)
    return bo_phan_tich.tra_loi_cau_hoi()


if __name__ == "__main__":
    du_lieu_mau = pd.DataFrame(
        {
            "ma_don_hang": ["DH01", "DH01", "DH02", "DH03", "DH04", "DH05", "DH06"],
            "trang_thai": [
                "delivered",
                "delivered",
                "canceled",
                "delivered",
                "delivered",
                "delivered",
                "delivered",
            ],
            "ngay_dat_hang": [
                "2017-01-01",
                "2017-01-01",
                "2017-01-05",
                "2017-01-05",
                "2017-02-10",
                "2017-02-24",
                "2017-02-24",
            ],
            "tong_tien": [120.0, 80.0, 250.0, 100.0, 90.0, 150.0, 50.0],
            "ten_ngay_le": [
                "New Year's Day",
                "New Year's Day",
                "Ngay thuong",
                "Ngay thuong",
                "Ngay thuong",
                "Carnival Friday",
                "Carnival Friday",
            ],
        }
    )
    cau_hinh_chung = doc_cau_hinh("cau_hinh.yaml")
    BoPhanTich.cai_dat_cau_hinh(cau_hinh_chung)
    print("1. KIEM THU HAM TONG_HOP")
    bang = tong_hop(du_lieu_mau, ["thang", "loai_ngay"])
    print(bang.to_string(index=False))

    print("2. KIEM THU HAM TRA_LOI_CAU_HOI")
    ket_qua = tra_loi_cau_hoi(du_lieu_mau)
    for ten_cau, gia_tri in ket_qua.items():
        print(f"\n--- {ten_cau} ---")
        if isinstance(gia_tri, pd.DataFrame):
            print(gia_tri.to_string(index=False))
        elif isinstance(gia_tri, dict):
            for khoa, noi_dung in gia_tri.items():
                if isinstance(noi_dung, pd.DataFrame):
                    print(f"{khoa}:")
                    print(noi_dung.to_string(index=False))
                else:
                    print(f"{khoa}: {noi_dung}")

    print("3. KIEM THU CAC NGOAI LE")
    for ten_ca, du_lieu_loi in [
        ("bang rong", pd.DataFrame()),
        ("thieu cot", du_lieu_mau.drop(columns=["ten_ngay_le"])),
        ("cot toan NaN", du_lieu_mau.assign(tong_tien=None)),
        ("sai dinh dang ngay", du_lieu_mau.assign(ngay_dat_hang="2017-99-99")),
    ]:
        try:
            tra_loi_cau_hoi(du_lieu_loi)
        except LoiPhanTich as err:
            print(f"[Danh dau - {ten_ca}] {err}")

    try:
        tong_hop(du_lieu_mau, ["cot_khong_ton_tai"])
    except LoiPhanTich as err:
        print(f"[Danh dau - cot gom nhom sai] {err}")
