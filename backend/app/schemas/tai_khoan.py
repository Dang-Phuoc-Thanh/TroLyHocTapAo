from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class VaiTroOut(BaseModel):
    ma_vai_tro:str
    ten_vai_tro:str

class TaiKhoanOut(BaseModel):
    ma_nguoi_dung:str
    ho_ten:Optional[str]=None
    tinh_trang:Optional[str]=None
    ngay_tao:Optional[datetime]=None
    vai_tro:list[VaiTroOut]=[]

class DanhSachTaiKhoanOut(BaseModel):
    tong:int
    muc:list[TaiKhoanOut]  


class SinhVienTaoInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ten_sinh_vien: str = Field(min_length=1, max_length=255)
    ngay_sinh: Optional[date] = None
    gioi_tinh: Literal["Nam", "Nữ", "Khác"]
    dia_chi_lien_he: Optional[str] = Field(default=None, max_length=255)
    email: EmailStr = Field(max_length=255)
    so_dien_thoai: str = Field(pattern=r"^\d{10}$")
    khoa_hoc: str = Field(min_length=1, max_length=255)
    trang_thai_hoc_tap: Literal[
        "Đang học", "Bảo lưu", "Đã tốt nghiệp", "Thôi học", "Nghỉ học"
    ] = "Đang học"
    ma_lop_sinh_hoat: str = Field(min_length=1, max_length=20)
    ma_chuong_trinh_dao_tao: str = Field(min_length=1, max_length=20)


class GiangVienTaoInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ten_giang_vien: str = Field(min_length=1, max_length=255)
    ma_hoc_vi: str = Field(min_length=1, max_length=10)
    ngay_sinh: date
    gioi_tinh: Literal["Nam", "Nữ", "Khác"]
    so_dien_thoai: str = Field(pattern=r"^\d{10}$")
    email: EmailStr = Field(max_length=255)
    dia_chi_lien_he: Optional[str] = Field(default=None, max_length=255)
    ma_nganh: str = Field(min_length=1, max_length=20)


class TaoTaiKhoanInput(BaseModel):
    model_config =ConfigDict(extra="forbid")

    ma_nguoi_dung: str = Field(min_length=3, max_length=14, pattern=r"^[A-Za-z0-9_.-]+$")
    mat_khau:str=Field(min_length=8,max_length=72)
    ma_vai_tro:list[str] =Field(min_length=1)
    sinh_vien: Optional[SinhVienTaoInput] = None
    giang_vien: Optional[GiangVienTaoInput] = None

class SuaTaiKhoanInput(BaseModel):
    model_config=ConfigDict(extra="forbid")

    ma_vai_tro: Optional[list[str]] = Field(default=None, min_length=1)
    mat_khau_moi: Optional[str] = Field(default=None, min_length=8)
    tinh_trang: Optional[Literal["Hoạt động", "Khóa"]] = None  


    