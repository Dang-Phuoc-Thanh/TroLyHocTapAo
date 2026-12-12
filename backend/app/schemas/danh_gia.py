from pydantic import BaseModel,Field,ConfigDict
from datetime import datetime

class DanhGiaInput(BaseModel):
    DiemTocDoPhanHoi:float=Field(ge=1,le=5)
    DiemTraiNghiem:float=Field(ge=1,le=5)
    NoiDungGopY:str|None=None


class DanhGiaOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    MaDanhGia:int
    MaSinhVien:str
    DiemTocDoPhanHoi:float
    DiemTraiNghiem:float
    NoiDungGopY:str|None=None
    ThoiGianDanhGia:datetime|None=None

class DanhGiaAdminOutput(DanhGiaOutput):
    TenSinhVien:str|None=None
    