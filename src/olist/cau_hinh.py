from pathlib import Path

import yaml

try:
    from olist.ngoai_le import LoiDocCauHinh
except ImportError:
    from ngoai_le import LoiDocCauHinh


def doc_cau_hinh(duong_dan: str | Path) -> dict:
    """Doc cau hinh tai duong dan

    Tham so:
        duong_dan: Noi luu file .yaml

    Tra ve:
        Dict chua cau hinh cua toan bo do an

    Ngoai le:
        Khong co
    """
    if duong_dan is None or duong_dan == "":
        raise LoiDocCauHinh("Duong dan cau hinh khong ton tai")
    p = Path(duong_dan)
    with p.open("r", encoding="utf-8") as f:
        cau_hinh = yaml.safe_load(f)
    return cau_hinh


if __name__ == "__main__":
    cau_hinh = doc_cau_hinh("cau_hinh.yaml")
    print(cau_hinh["duong_dan"])
