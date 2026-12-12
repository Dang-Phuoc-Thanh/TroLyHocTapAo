from datetime import date
from typing import Optional
from pydantic import BaseModel,Field ,EmailStr, ConfigDict

class HoSoSinhVienOut(BaseModel):
    ma_sinh_vien:str
    ten_sinh_vien:str
    ngay_sinh:Optional[date]
    gioi_tinh:str
    dia_chi_lien_he:Optional[str]
    email:EmailStr
    so_dien_thoai:str
    khoa_hoc:str
    trang_thai_hoc_tap:Optional[str]
    ten_lop_sinh_hoat:Optional[str]
    chuong_trinh_dao_tao:Optional[str]
    ten_nganh:Optional[str]


class LienHeUpdate(BaseModel):

    model_config=ConfigDict(extra="forbid")

    so_dien_thoai:Optional[str]=Field(default=None,pattern=r"^\d{10}$")
    email:Optional[EmailStr]=None
    dia_chi_lien_he:Optional[str]=Field(default=None,max_length=255)

class DoiMatKhauInput(BaseModel):

    mat_khau_cu:str
    mat_khau_moi:str=Field(min_length=8,max_length=72)
