import pandas as pd
import pytest

from olist.bieu_do import BoBieuDo, ve_bieu_do
from olist.cau_hinh import doc_cau_hinh
from olist.ngoai_le import LoiVeBieuDo

BoBieuDo.cai_dat_cau_hinh(doc_cau_hinh("cau_hinh.yaml"))


def test_ve_bieu_do_hop_le(tmp_path):
    """Kiem tra ve bieu do voi du lieu hop le"""
    du_lieu = pd.read_csv("tests/du_lieu_mau/du_lieu_bieu_do_mau.csv")
    cac_duong_dan = ve_bieu_do(du_lieu, tmp_path)
    assert len(cac_duong_dan) == 8  # du so luong bieu do va bang tao ra
    assert (
        cac_duong_dan[0].exists() and cac_duong_dan[0].name == "bieu_do_1.png"
    )  # bieu do/bang ton tai va dung ten
    assert cac_duong_dan[1].exists() and cac_duong_dan[1].name == "bieu_do_2.png"
    assert cac_duong_dan[2].exists() and cac_duong_dan[2].name == "bieu_do_3.png"
    assert cac_duong_dan[3].exists() and cac_duong_dan[3].name == "bieu_do_4.png"
    assert cac_duong_dan[4].exists() and cac_duong_dan[4].name == "bang_1.csv"
    assert cac_duong_dan[5].exists() and cac_duong_dan[5].name == "bang_2.csv"
    assert cac_duong_dan[6].exists() and cac_duong_dan[6].name == "bang_3.csv"
    assert cac_duong_dan[7].exists() and cac_duong_dan[7].name == "bang_4.csv"


def test_ve_bieu_do_bang_rong(tmp_path):
    """Ca bien: Kiem tra ve bieu do khi du lieu rong"""
    with pytest.raises(LoiVeBieuDo):
        ve_bieu_do(pd.DataFrame(), tmp_path)
