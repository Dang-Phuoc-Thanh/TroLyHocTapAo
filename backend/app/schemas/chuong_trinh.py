from typing import Optional

from pydantic import BaseModel


class ChuongTrinhDaoTaoOut(BaseModel):
    ma_chuong_trinh_dao_tao: str
    ten_chuong_trinh_dao_tao: str
    ma_bac_dao_tao: str
    nam_hieu_luc: int
    tong_tin_chi_bat_buoc: Optional[int] = None          # None = chưa có số liệu
    tong_tin_chi_tu_chon_bat_buoc: Optional[int] = None
