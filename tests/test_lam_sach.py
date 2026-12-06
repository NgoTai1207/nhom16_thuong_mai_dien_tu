"""Kiem thu don vi cho module lam_sach_du_lieu."""

from pathlib import Path

import pandas as pd
import pytest

from olist.cau_hinh import doc_cau_hinh
from olist.lam_sach_du_lieu import (
    BangRongError,
    BoLamSach,
    DuLieuKhongHopLeError,
    LoiLamSach,
    ThieuCotError,
    lam_sach,
    thong_ke_lam_sach,
)

THU_MUC_GOC = Path(__file__).resolve().parents[1]
DUONG_DAN_CAU_HINH = THU_MUC_GOC / "cau_hinh.yaml"
THU_MUC_MAU = Path(__file__).parent / "du_lieu_mau"


@pytest.fixture(autouse=True)
def nap_cau_hinh_chung() -> None:
    """Nap cau hinh tu cau_hinh.yaml cho BoLamSach truoc moi bai kiem thu."""
    BoLamSach.cai_dat_cau_hinh(doc_cau_hinh(DUONG_DAN_CAU_HINH))


def test_lam_sach_du_lieu_hop_le() -> None:
    """Ham 1: doc mau_orders.csv va mau_items.csv, kiem tra lam sach va khong sua bang goc."""
    don = pd.read_csv(THU_MUC_MAU / "mau_orders.csv")
    ban_sao_don = don.copy()
    kq_don = lam_sach(don)

    pd.testing.assert_frame_equal(don, ban_sao_don)
    assert kq_don["ma_don_hang"].tolist() == ["o1", "o3", "o4"]
    assert kq_don["trang_thai"].tolist() == ["delivered", "shipped", "canceled"]

    san_pham = pd.read_csv(THU_MUC_MAU / "mau_items.csv")
    kq_sp = lam_sach(san_pham)
    assert kq_sp["ma_don_hang"].tolist() == ["a1", "a2", "a4", "a6"]
    assert kq_sp["phi_van_chuyen"].tolist() == [2.0, 3.5, 0.0, 0.0]


def test_lam_sach_bang_rong() -> None:
    """Ham 2 (ca bien): bang rong phai phat sinh BangRongError."""
    with pytest.raises(BangRongError):
        lam_sach(pd.DataFrame())


def test_lam_sach_thieu_cot_bat_buoc() -> None:
    """Ham 3 (ca bien): doc mau_items.csv, bo bot 1 cot bat buoc de bat ThieuCotError."""
    mau = pd.read_csv(THU_MUC_MAU / "mau_items.csv")
    with pytest.raises(ThieuCotError):
        lam_sach(mau.drop(columns=["phi_van_chuyen"]))


def test_lam_sach_cot_toan_gia_tri_thieu() -> None:
    """Ham 4 (ca bien): gan cot gia_tien toan gia tri thieu de bat DuLieuKhongHopLeError."""
    mau = pd.read_csv(THU_MUC_MAU / "mau_items.csv")
    mau["gia_tien"] = None
    with pytest.raises(DuLieuKhongHopLeError):
        lam_sach(mau)