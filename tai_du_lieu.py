import shutil
import sys
from io import StringIO
from pathlib import Path

import kagglehub
import pandas as pd
import requests

THU_MUC_GOC = Path(__file__).resolve().parent
sys.path.insert(0, str(THU_MUC_GOC / "src"))

from olist.cau_hinh import doc_cau_hinh

CAU_HINH = "cau_hinh.yaml"
URL_HOLIDAYS = "https://www.timeanddate.com/holidays/brazil/2017"
HEADER = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,"
        "application/xml;q=0.9,*/*;q=0.8"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

if __name__ == "__main__":
    cau_hinh_chung = doc_cau_hinh(CAU_HINH)
    p = Path(cau_hinh_chung["thu_muc_data"])
    p.mkdir(parents=True, exist_ok=True)

    # Tai du lieu orders va order_items tu Kaggle
    orders = kagglehub.dataset_download(
        "olistbr/brazilian-ecommerce", path="olist_orders_dataset.csv"
    )
    items = kagglehub.dataset_download(
        "olistbr/brazilian-ecommerce", path="olist_order_items_dataset.csv"
    )
    thu_muc_raw = Path(cau_hinh_chung["thu_muc_raw"])
    thu_muc_raw.mkdir(parents=True, exist_ok=True)
    shutil.copy2(orders, cau_hinh_chung["duong_dan"]["data_orders"])
    shutil.copy2(items, cau_hinh_chung["duong_dan"]["data_items"])

    # Tai du lieu ngay le o Brazil nam 2017
    response = requests.get(URL_HOLIDAYS, headers=HEADER, timeout = 30)
    response.raise_for_status()
    bang = pd.read_html(StringIO(response.text))[0]
    bang.columns = bang.columns.get_level_values(-1)
    duong_dan = Path(cau_hinh_chung["thu_muc_raw"])
    duong_dan.mkdir(parents=True, exist_ok=True)
    bang.to_csv(
        cau_hinh_chung["duong_dan"]["data_holidays"], index=False, encoding="utf-8-sig"
    )
