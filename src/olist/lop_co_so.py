from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class NguonDuLieu(ABC):
    """Lop truu tuong dai dien cho nguon du lieu dau vao.

    Thuoc tinh:
        ten_bang: Ten dinh danh cua bang du lieu.
        duong_dan: Duong dan toi tep du lieu nguon.
        dataframe: Bang du lieu DataFrame sau khi nap (mac dinh la None).
    """

    def __init__(self, duong_dan: Path | str, ten_bang: str = "") -> None:
        """Khoi tao cac thuoc tinh co ban cho nguon du lieu.

        Tham so:
            duong_dan: Duong dan toi tep du lieu dau vao.
            ten_bang: Ten bang du lieu tuong ung (mac dinh la chuoi rong).

        Tra ve:
            Khong co

        Ngoai le:
            Khong co
        """
        self.ten_bang = ten_bang
        self.duong_dan = Path(duong_dan)
        self.dataframe: pd.DataFrame | None = None

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Phuong thuc truu tuong nap du lieu va tra ve DataFrame.

        Tham so: Khong co.
        Tra ve: Bang du lieu pd.DataFrame da nap.
        Ngoai le: Khong co.
        """

    @classmethod
    @abstractmethod
    def cai_dat_cau_hinh(cls, cau_hinh: dict) -> None:
        """Cap nhat cau hinh chung cua lop

        Tham so:
            cau_hinh: Cau hinh cua do an

        Tra ve:
            Khong co

        Ngoai le:
            Khong co
        """

    @classmethod
    def tao_va_nap(cls, duong_dan: Path | str) -> "NguonDuLieu":
        """Tao doi tuong tu duong dan va thuc hien nap du lieu.

        Tham so:
            duong_dan: Duong dan toi tep du lieu dau vao.
        Tra ve: Doi tuong thuoc lop con da nap san du lieu.
        Ngoai le: Khong co.
        """
        doi_tuong = cls(duong_dan)  # Khoi tao doi tuong tu lop con dang goi ham
        doi_tuong.nap()  # Goi phuong thuc nap() cua doi tuong do
        return doi_tuong

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien thong tin doi tuong nguon du lieu.

        Tham so: Khong co.
        Tra ve: Chuoi mo ta ten lop, ten bang, duong dan va so dong da nap.
        Ngoai le: Khong co.
        """
        if self.dataframe is not None:  # Kiem tra xem bang da duoc nap du lieu chua
            so_dong, so_cot = (
                self.dataframe.shape
            )  # Nap roi thi lay tong so dong duoc nap vao
        else:
            so_dong, so_cot = "Chua nap", "Chua nap"
        return (
            f"{type(self).__name__}(ten_bang = '{self.ten_bang}', "
            f"duong_dan = '{self.duong_dan}', so_dong = {so_dong}, so_cot = {so_cot})"
        )


if __name__ == "__main__":
    print("--KIEM TRA THU LOP TRUU TUONG NguonDuLieu--")
    try:
        NguonDuLieu(
            "data/raw/olist_orders_dataset.csv"
        )  # Thu khoi tao truc tiep lop truu tuong
    except TypeError as loi:
        print("Khong cho phep tao doi tuong truc tiep tu lop truu tuong.")
        print(f"Chi tiet loi Python la: {loi}")
