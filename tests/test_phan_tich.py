from pathlib import Path

import pandas as pd
import pytest

from olist.ngoai_le import LoiPhanTich, NgoaiLe
from olist.phan_tich import tong_hop, tra_loi_cau_hoi, BoPhanTich
from olist.cau_hinh import doc_cau_hinh

DUONG_DAN_MAU = (
    Path(__file__).resolve().parent / "du_lieu_mau" / "du_lieu_phan_tich_mau.csv"
)
BoPhanTich.cai_dat_cau_hinh(doc_cau_hinh("cau_hinh.yaml"))


def _doc_du_lieu_mau() -> pd.DataFrame:
    """Doc tep du lieu mau phuc vu kiem thu phan tich."""
    return pd.read_csv(DUONG_DAN_MAU)


def test_tong_hop_du_lieu_hop_le() -> None:
    """Kiem tra ket qua tong hop theo thang va loai ngay tren du lieu hop le."""
    df = _doc_du_lieu_mau()
    ket_qua = tong_hop(df, theo=["thang", "loai_ngay"])

    cot_ky_vong = {
        "thang",
        "loai_ngay",
        "so_ngay",
        "so_don_hang",
        "so_don_thanh_cong",
        "doanh_thu",
        "don_trung_binh_ngay",
        "doanh_thu_trung_binh_ngay",
    }
    assert cot_ky_vong.issubset(set(ket_qua.columns))
    assert len(ket_qua) == 4

    thang_1_le = ket_qua[
        (ket_qua["thang"] == 1) & (ket_qua["loai_ngay"] == "Ngay le")
    ].iloc[0]
    assert thang_1_le["so_ngay"] == 1
    assert thang_1_le["so_don_hang"] == 2
    assert thang_1_le["so_don_thanh_cong"] == 1
    assert thang_1_le["doanh_thu"] == pytest.approx(300.0)
    assert thang_1_le["don_trung_binh_ngay"] == pytest.approx(2.0)
    assert thang_1_le["doanh_thu_trung_binh_ngay"] == pytest.approx(300.0)

    thang_2_thuong = ket_qua[
        (ket_qua["thang"] == 2) & (ket_qua["loai_ngay"] == "Ngay thuong")
    ].iloc[0]
    assert thang_2_thuong["so_ngay"] == 2
    assert thang_2_thuong["so_don_hang"] == 8
    assert thang_2_thuong["so_don_thanh_cong"] == 3
    assert thang_2_thuong["doanh_thu"] == pytest.approx(700.0)
    assert thang_2_thuong["don_trung_binh_ngay"] == pytest.approx(4.0)
    assert thang_2_thuong["doanh_thu_trung_binh_ngay"] == pytest.approx(350.0)


def test_tong_hop_bang_rong() -> None:
    """Kiem tra phat sinh LoiPhanTich khi truyen bang rong vao tong_hop."""
    df_rong = pd.DataFrame(
        columns=[
            "ma_don_hang",
            "trang_thai",
            "ngay_dat_hang",
            "tong_tien",
            "ten_ngay_le",
        ]
    )
    with pytest.raises(LoiPhanTich) as thong_tin_loi:
        tong_hop(df_rong, theo=["loai_ngay"])
    assert isinstance(thong_tin_loi.value, NgoaiLe)


def test_tong_hop_thieu_cot_bat_buoc() -> None:
    """Kiem tra phat sinh LoiPhanTich khi bang thieu cot bat buoc."""
    df_thieu_cot = _doc_du_lieu_mau().drop(columns=["ten_ngay_le"])
    with pytest.raises(LoiPhanTich):
        tong_hop(df_thieu_cot, theo=["loai_ngay"])


def test_tra_loi_cau_hoi_du_lieu_hop_le() -> None:
    """Kiem tra ket qua tra loi 4 cau hoi phan tich theo quy uoc do an."""
    df = _doc_du_lieu_mau()
    ket_qua = tra_loi_cau_hoi(df)

    assert isinstance(ket_qua, dict)
    assert set(ket_qua.keys()) == {"cau_1", "cau_2", "cau_3", "cau_4"}

    cau_1 = ket_qua["cau_1"]
    assert cau_1["tong_don_hang"] == 18
    assert cau_1["tong_doanh_thu"] == pytest.approx(2100.0)
    assert cau_1["so_ngay"] == 6
    assert cau_1["don_trung_binh_ngay"] == pytest.approx(3.0)
    assert cau_1["doanh_thu_trung_binh_ngay"] == pytest.approx(350.0)

    cau_2 = ket_qua["cau_2"]
    assert isinstance(cau_2, pd.DataFrame)
    assert list(cau_2["don_trung_binh_ngay_le"]) == pytest.approx([2.0, 4.0])
    assert list(cau_2["don_trung_binh_ngay_thuong"]) == pytest.approx([2.0, 4.0])

    cau_3 = ket_qua["cau_3"]
    assert isinstance(cau_3, pd.DataFrame)
    assert list(cau_3["doanh_thu_trung_binh_ngay_le"]) == pytest.approx([300.0, 900.0])
    assert list(cau_3["doanh_thu_trung_binh_ngay_thuong"]) == pytest.approx(
        [100.0, 350.0]
    )

    cau_4 = ket_qua["cau_4"]
    assert isinstance(cau_4["bang_so_sanh"], pd.DataFrame)
    assert cau_4["chenh_lech_don_phan_tram"] == pytest.approx(0.0)
    assert cau_4["chenh_lech_doanh_thu_phan_tram"] == pytest.approx(166.67)


def test_tra_loi_cau_hoi_bang_rong() -> None:
    """Kiem tra phat sinh LoiPhanTich khi truyen bang rong vao tra_loi_cau_hoi."""
    df_rong = pd.DataFrame(
        columns=[
            "ma_don_hang",
            "trang_thai",
            "ngay_dat_hang",
            "tong_tien",
            "ten_ngay_le",
        ]
    )
    with pytest.raises(LoiPhanTich):
        tra_loi_cau_hoi(df_rong)


def test_tra_loi_cau_hoi_cot_toan_gia_tri_thieu() -> None:
    """Kiem tra phat sinh LoiPhanTich khi mot cot bat buoc toan gia tri thieu."""
    df_toan_nan = _doc_du_lieu_mau()
    df_toan_nan["tong_tien"] = float("nan")
    with pytest.raises(LoiPhanTich):
        tra_loi_cau_hoi(df_toan_nan)


def test_tong_hop_sai_dinh_dang_ngay() -> None:
    """Kiem tra phat sinh LoiPhanTich khi cot ngay_dat_hang chua gia tri ngay khong hop le."""
    df_sai_ngay = _doc_du_lieu_mau()
    df_sai_ngay.loc[0, "ngay_dat_hang"] = "2017-99-99"
    with pytest.raises(LoiPhanTich):
        tong_hop(df_sai_ngay, theo=["loai_ngay"])


def test_tong_hop_cot_gom_nhom_khong_hop_le() -> None:
    """Kiem tra phat sinh LoiPhanTich khi cot gom nhom bi trung lap hoac khong ton tai."""
    df = _doc_du_lieu_mau()
    with pytest.raises(LoiPhanTich):
        tong_hop(df, theo=["thang", "thang"])
    with pytest.raises(LoiPhanTich):
        tong_hop(df, theo=["cot_khong_ton_tai"])


def test_tra_loi_cau_hoi_thieu_nhom_so_sanh() -> None:
    """Kiem tra phat sinh LoiPhanTich khi du lieu chi co ngay thuong, thieu ngay le de so sanh."""
    df_chi_ngay_thuong = _doc_du_lieu_mau()
    df_chi_ngay_thuong["ten_ngay_le"] = ""
    with pytest.raises(LoiPhanTich):
        tra_loi_cau_hoi(df_chi_ngay_thuong)
