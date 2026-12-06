import pytest
import pandas as pd
from olist import bieu_do
from olist.cau_hinh import doc_cau_hinh

def test_ve_bieu_do_hop_le(tmp_path):
    """Kiem tra ve bieu do voi du lieu hop le"""
    bieu_do.BoBieuDo.cai_dat_cau_hinh(doc_cau_hinh("cau_hinh.yaml"))
    du_lieu = pd.read_csv("tests/du_lieu_mau/du_lieu_kiem_thu_bieu_do.csv")
    cac_duong_dan = bieu_do.ve_bieu_do(du_lieu, tmp_path)
    assert len(cac_duong_dan) == 4 #du so luong bieu do tao ra
    assert cac_duong_dan[0].exists() and  cac_duong_dan[0].name == "bieu_do_1.png" #bieu do ton tai va dung ten
    assert cac_duong_dan[1].exists() and  cac_duong_dan[1].name == "bieu_do_2.png"
    assert cac_duong_dan[2].exists() and  cac_duong_dan[2].name == "bieu_do_3.png"
    assert cac_duong_dan[3].exists() and  cac_duong_dan[3].name == "bieu_do_4.png"

def test_ve_bieu_do_bang_rong(tmp_path):
    """Ca bien: Kiem tra ve bieu do khi du lieu rong"""
    with pytest.raises(bieu_do.LoiVeBieuDo):
        bieu_do.ve_bieu_do(pd.DataFrame(), tmp_path)