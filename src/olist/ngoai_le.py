class NgoaiLe(Exception):
    """Lop ngoai le co so chung cho toan bo chuong trinh phan tich."""


class LoiNapDuLieu(NgoaiLe):
    """Ngoai le phat sinh khi doc hoac kiem tra tep du lieu dau vao."""


class LoiLamSach(NgoaiLe):
    """Ngoai le phat sinh trong qua trinh lam sach va chuan hoa du lieu."""


class LoiKetHop(NgoaiLe):
    """Ngoai le phat sinh khi gop cac bang du lieu."""


class LoiPhanTich(NgoaiLe):
    """Ngoai le phat sinh khi du lieu dau vao cho phan tich khong hop le."""


class LoiVeBieuDo(NgoaiLe):
    """Ngoai le phat sinh trong qua trinh ve va luu bieu do."""


class LoiDocCauHinh(NgoaiLe):
    """Ngoai le phat sinh khi doc hoac kiem tra tep cau hinh."""


class LoiQuyTrinh(NgoaiLe):
    """Ngoai le phat sinh trong luc dieu phoi chuong trinh"""
