"""Kiem thu don vi cho module lam_sach."""

import pandas as pd
import pytest

from olist.lam_sach_du_lieu import (
    BangRongError,
    COT_HOLIDAYS,
    COT_ITEMS,
    COT_ORDERS,
    DuLieuKhongHopLeError,
    LoiLamSach,
    ThieuCotError,
    lam_sach,
    thong_ke_lam_sach,
)


def test_lam_sach_orders_binh_thuong() -> None:
    """Kiem tra lam sach bang orders: loc nam 2017, chuan hoa chuoi va bo trung."""
    hang = ["c1", " DELIVERED ", "2017-01-05 10:00:00", None, None, None, "2017-02-01"]
    don = pd.DataFrame(
        [
            ["o1"] + hang,
            ["o2"] + hang[:2] + ["2016-12-30 09:00:00"] + hang[3:],
            ["o1"] + hang,
            ["o3"] + hang[:2] + ["2017-06-10 08:00:00"] + hang[3:],
            ["o4"] + hang[:2] + [None] + hang[3:],
        ],
        columns=COT_ORDERS,
    )
    ban_sao = don.copy()
    kq1 = lam_sach(don)
    kq2 = lam_sach(don)

    pd.testing.assert_frame_equal(don, ban_sao)
    pd.testing.assert_frame_equal(kq1, kq2)
    assert kq1["ma_don_hang"].tolist() == ["o1", "o3"]
    assert kq1.loc[0, "trang_thai"] == "delivered"


def test_lam_sach_holiday_binh_thuong() -> None:
    """Kiem tra lam sach bang holiday: them nam 2017 va bo ngay sai."""
    le = pd.DataFrame(
        [
            ["01-Jan", "Sunday", "New Year ", "National Holiday"],
            [None, None, None, None],
            ["xx-yy", "Monday", "Loi", "Observance"],
            ["25-Dec", "Monday", "Christmas", "National Holiday"],
        ],
        columns=COT_HOLIDAYS,
    )
    kq = lam_sach(le)
    assert kq["ten_ngay_le"].tolist() == ["New Year", "Christmas"]
    assert kq["loai_ngay_le"].tolist() == ["national holiday", "national holiday"]


def test_lam_sach_bang_rong() -> None:
    """Ca bien 1: bang rong phai nem ra BangRongError (ke thua LoiLamSach)."""
    with pytest.raises(BangRongError):
        lam_sach(pd.DataFrame())


def test_lam_sach_thieu_cot_bat_buoc() -> None:
    """Ca bien 2: thieu mot cot bat buoc phai nem ra ThieuCotError."""
    mau = pd.DataFrame(
        [["a1", 1, "p1", "s1", "2017-01-05", "10.5", "2"]],
        columns=COT_ITEMS,
    )
    with pytest.raises(ThieuCotError):
        lam_sach(mau.drop(columns=["phi_van_chuyen"]))


def test_lam_sach_cot_toan_gia_tri_thieu() -> None:
    """Ca bien 3: cot toan gia tri thieu phai nem ra DuLieuKhongHopLeError."""
    mau = pd.DataFrame(
        [["a1", 1, "p1", "s1", "2017-01-05", None, "2"]],
        columns=COT_ITEMS,
    )
    with pytest.raises(DuLieuKhongHopLeError):
        lam_sach(mau)


def test_thong_ke_lam_sach_bat_bien() -> None:
    """Kiem thu bat bien: doi chieu thong_ke_lam_sach voi so tinh tay."""
    mau = pd.DataFrame(
        [
            [" a1", 1, "p1", "s1", "2017-01-05 10:00:00", "10.5", "2"],
            ["b2", 1, "p2", "s2", None, "20", "abc"],
            [None, None, None, None, None, None, None],
            ["d4", 1, "p4", "s4", "2017-03-03", None, "5"],
            [" a1", 1, "p1", "s1", "2017-01-05 10:00:00", "10.5", "2"],
            ["e5", 1, "p5", "s5", "khong-phai-ngay", "30", None],
        ],
        columns=COT_ITEMS,
    )
    ket_qua = lam_sach(mau)
    ket_qua_tk = thong_ke_lam_sach(mau, ket_qua)

    assert ket_qua_tk == {
        "gia_tri_thieu": 8,
        "ban_ghi_trung": 1,
        "kieu_sai": 12,
        "danh_muc_chuan_hoa": 4,
    }


def test_thong_ke_lam_sach_bang_rong() -> None:
    """Ca bien cho thong_ke_lam_sach khi bang truoc bi rong."""
    with pytest.raises(LoiLamSach):
        thong_ke_lam_sach(pd.DataFrame(), pd.DataFrame())