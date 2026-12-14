from pydantic import BaseModel
from datetime import datetime
class TaiLieuOutput(BaseModel):
    MaTaiLieu:int
    TenFile:str
    DanhMuc:str
    MaChuongTrinhDaoTao:str|None=None
    DuongDan:str
    SoChunk:int
    TrangThai:str
    GhiChuLoi:str|None=None
    MaNguoiTaiLen:str
    NgayTao:datetime|None=None
    
