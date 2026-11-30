from abc import ABC, abstractmethod
from pathlib import Path
import pandas as pd


class NguonDuLieu(ABC):
    """Lop truu tuong dai dien cho nguon du lieu dau vao."""

    def __init__(self, duong_dan, ten_bang = ""):         # Tao mot doi tuong tu lop con
        self.ten_bang = ten_bang
        self.duong_dan = Path(duong_dan)
        self.dataframe = None

    @abstractmethod
    def nap(self):
        """Phuong thuc truu tuong nap du lieu va tra ve DataFrame."""
        pass

    @classmethod
    def tao_va_nap(cls, duong_dan):
        """Tao doi tuong tu duong dan va thuc hien nap du lieu."""
        
        doi_tuong = cls(duong_dan)                      # Khoi tao doi tuong tu lop con dang goi ham
        doi_tuong.nap()                                 # Goi phuong thuc nap() cua doi tuong do
        return doi_tuong

    def __repr__(self):
        """Tra ve chuoi bieu dien thong tin doi tuong nguon du lieu."""
        
        if self.dataframe is not None:                          # Kiem tra xem bang da duoc nap du lieu chua
            trang_thai = len(self.dataframe)                    # Nap roi thi lay tong so dong duoc nap vao
        else:
            trang_thai = "Chua nap"
        return (
            f"{type(self).__name__}(ten_bang = '{self.ten_bang}', "
            f"duong_dan = '{self.duong_dan}', so_dong = {trang_thai})"
        )


if __name__ == "__main__":
    print("--KIEM TRA THU LOP TRUU TUONG NguonDuLieu--")
    try:
        NguonDuLieu("data/raw/olist_orders_dataset.csv")            # Thu khoi tao truc tiep lop truu tuong
    except TypeError as loi:
        print(f"Khong cho phep tao doi tuong truc tiep tu lop truu tuong.")
        print(f"Chi tiet loi Python la: {loi}")
        