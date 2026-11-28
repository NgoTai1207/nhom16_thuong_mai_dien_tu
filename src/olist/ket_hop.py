import pandas as pd


class BoKetHop:
    """Lop BoKetHop dung de xu ly cac cong viec lien quan den gop bang du lieu"""
    def __init__(self, bang_orders: pd.DataFrame, bang_items: pd.DataFrame, 
                 bang_holidays: pd.DataFrame):
        self.bang_orders = bang_orders
        self.bang_items = bang_items
        self.bang_holidays = bang_holidays
    @staticmethod
    def tien_moi_don(df):
        """Tinh tong tien cho moi don hang ung voi ma_don_hang"""
        ket_qua = (df.groupby("ma_don_hang", as_index = False)
               ["gia_tien"].sum().round(2)
               .rename(columns ={"gia_tien": "tong_tien"}))
        return ket_qua
    @staticmethod
    def giu_lai_cot(df, *cac_cot):
        """Tra ve DataFrame chua cac cot nam trong list cac_cot"""
        return df[list(cac_cot)]
    def gop_bang(self):
        """Gop ba bang du lieu, tra ve DataFrame voi cac cot can cho viec phan tich"""
        bang_tien_don = BoKetHop.tien_moi_don(self.bang_items)
        trung_gian = (pd.merge(bang_orders, bang_tien_don, 
                               on = 'ma_don_hang', how = 'left'))
        ket_qua = (pd.merge(trung_gian,bang_holidays, 
                    left_on = 'ngay_dat_hang', right_on = 'ngay', how = 'left')
                .drop(columns=["ngay"])
                .fillna({"tong_tien": 0, "ten_ngay_le": 'Ngay thuong'})  #Ngay khong phai ngay le thi dien "Ngay thuong", don hang nao khong co trong bang_items thi tong_tien = 0
                .sort_values(by=["ngay_dat_hang"], ascending= True)
                .reset_index(drop=True))
        return BoKetHop.giu_lai_cot(ket_qua, "ma_don_hang", "trang_thai", 
                               "ngay_dat_hang", "tong_tien", "ten_ngay_le")

def gop_ba_bang(bang_orders: pd.DataFrame, bang_items: pd.DataFrame, 
                 bang_holidays: pd.DataFrame) -> pd.DataFrame:
    """Gop ba bang du lieu va giu lai cac cot can thiet

    Tham so:
        bang_orders: du lieu orders da lam sach
        bang_items: du lieu order_items da lam sach
        bang_holidays: du lieu holidays da lam sach

    Tra ve: 
        Bang moi, moi dong gom ma_don_hang, trang_thai, ngay_dat_hang, tong_tien, ten_ngay_le
    """
    doi_tuong = BoKetHop(bang_orders, bang_items, bang_holidays)
    return doi_tuong.gop_bang()


if __name__ == "__main__":
    bang_orders = pd.read_csv('data/interim/orders_clean.csv')
    bang_items = pd.read_csv('data/interim/order_items_clean.csv')
    bang_holidays = pd.read_csv('data/interim/holiday_clean.csv')
    bang = gop_ba_bang(bang_orders, bang_items, bang_holidays)
    print(bang.shape)
    print(bang.iloc[0])
    print(bang.iloc[-1])
    print("Dem so o trong: ", bang.isna().sum().sum())
    bang.to_csv('data/processed/data_clean.csv',index= False, encoding="utf-8-sig")

