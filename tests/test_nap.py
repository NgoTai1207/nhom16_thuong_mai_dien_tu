import pandas as pd
import pytest

from olist import cau_hinh
from olist.nap import (
    LoiNapDuLieu,
    NguonHoliday,
    NguonOrder,
    NguonOrderItem,
    nap_du_lieu,
)

# Nap cau hinh chung truoc khi chay cac ham kiem thu
cau_hinh_chung = cau_hinh.doc_cau_hinh("cau_hinh.yaml")
NguonOrder.cai_dat_cau_hinh(cau_hinh_chung)
NguonOrderItem.cai_dat_cau_hinh(cau_hinh_chung)
NguonHoliday.cai_dat_cau_hinh(cau_hinh_chung)


def test_nap_du_lieu_thanh_cong() -> None:
    """Nap tep CSV hop le, kiem tra kieu DataFrame, so dong va ten cot."""
    
    df = nap_du_lieu("tests/du_lieu_mau/mau_orders.csv")

    assert isinstance(df, pd.DataFrame)                         # Kiem tra kieu tra ve la DataFrame
    assert len(df) == 20                                        # Kiem tra doc du 20 dong du lieu
    assert list(df.columns) == cau_hinh_chung["cac_cot_orders"] # Kiem tra ten cot da doi sang tieng Viet


def test_nap_du_lieu_bang_rong() -> None:
    """Nap tep CSV chi co dong tieu de cot, kiem tra phat sinh LoiNapDuLieu."""
    
    with pytest.raises(LoiNapDuLieu):
        nap_du_lieu("tests/du_lieu_mau/mau_orders_bang_rong.csv")


def test_nap_du_lieu_khong_tim_thay_tep() -> None:
    """Nap tep khong ton tai, kiem tra phat sinh LoiNapDuLieu."""
   
    with pytest.raises(LoiNapDuLieu):
        nap_du_lieu("tests/du_lieu_mau/tep_khong_ton_tai_orders.csv")


def test_nap_du_lieu_thieu_cot() -> None:
    """Nap tep CSV thieu cot bat buoc, kiem tra phat sinh LoiNapDuLieu."""
    
    with pytest.raises(LoiNapDuLieu):
        nap_du_lieu("tests/du_lieu_mau/mau_orders_thieu_cot.csv")