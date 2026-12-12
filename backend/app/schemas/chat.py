from pydantic import BaseModel

class ChatInput(BaseModel):
    cau_hoi:str
    ma_phien_hoi_thoai:int|None=None

class ChatOutput(BaseModel):
    cau_tra_loi:str
    ma_phien_hoi_thoai:int
    nguon:list[dict]
    nhom:str|None=None
    