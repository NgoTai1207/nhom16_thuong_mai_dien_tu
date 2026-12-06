import sys
import argparse
from pathlib import Path

THU_MUC_GOC = Path(__file__).resolve().parent
sys.path.insert(0, str(THU_MUC_GOC / "src"))

from olist import quy_trinh, cau_hinh

def phan_tich_tham_so():
    """Doc tham so nguoi dung nhap vao
    
    Tham so:
        Khong co

    Tra ve:
        ArgumentParser chua tham so do nguoi dung nhap vao

    Ngoai le:
        Khong co
    """
    parser = argparse.ArgumentParser(description = "Chuong trinh phan tich du lieu")
    parser.add_argument(
        "--giai-doan",
        required = True,
        choices = ["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"],
        help = "Giai doan muon thuc hien"
    )
    parser.add_argument(
        "--cau-hinh",
        default = "cau_hinh.yaml",
        help = "Duong dan file cau hinh .yaml"
    )
    return parser.parse_args()


def chuong_trinh():
    """Chay chuong trinh dua tren tham so duoc nguoi dung nhap vao"""
    args = phan_tich_tham_so()

    cau_hinh_chung = cau_hinh.doc_cau_hinh(args.cau_hinh)
    chay_chuong_trinh = quy_trinh.QuyTrinhPhanTich(cau_hinh_chung)

    if args.giai_doan == "nap":
        """Chay giai doan nap du lieu"""
        chay_chuong_trinh.chay_nap(*cau_hinh_chung["duong_dan"].values())
        print("[xong] nap")
    elif args.giai_doan == "lam-sach":
        """Chay giai doan lam sach va ket hop du lieu"""
        chay_chuong_trinh.chay_lam_sach()
        chay_chuong_trinh.chay_ket_hop()
        print("[xong] lam-sach")
    elif args.giai_doan == "phan-tich":
        """Chay giai doan phan tich du lieu"""
        chay_chuong_trinh.chay_phan_tich()
        print("[xong] phan-tich")
    elif args.giai_doan == "bieu-do":
        """Chay giai doan ve bieu do va bang du lieu"""
        chay_chuong_trinh.chay_bieu_do()
        print("[xong] bieu-do")
    elif args.giai_doan == "tat-ca":
        """Chay toan bo chuong trinh, xuat ra file tom_tat.json va toan bo nhat_ky.log"""
        chay_chuong_trinh.chay_tat_ca(*cau_hinh_chung["duong_dan"].values())
        print("[xong] tat-ca")



if __name__ == "__main__":
    try:
        chuong_trinh()
    except Exception as err:
        print(f"[loi] {err}", file = sys.stderr)
        sys.exit(1)
    else:
        sys.exit(0)