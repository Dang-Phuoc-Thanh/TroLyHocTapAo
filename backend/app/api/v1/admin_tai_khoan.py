from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import REQUIRE_ADMIN
from app.schemas.tai_khoan import (
    TaiKhoanOut,
    SuaTaiKhoanInput,
    TaoTaiKhoanInput,
    VaiTroOut,
    DanhSachTaiKhoanOut)
from app.services  import tai_khoan_service

router =APIRouter()
@router .get("/vai-tro",response_model=list[VaiTroOut])
def danh_sach_vai_tro(db:Session=Depends(get_db),admin=Depends(REQUIRE_ADMIN)):
    return tai_khoan_service.danh_sach_vai_tro(db)

@router.get("/du-lieu-form-tai-khoan")
def du_lieu_form_tai_khoan(db:Session=Depends(get_db),admin=Depends(REQUIRE_ADMIN)):
    return tai_khoan_service.du_lieu_form_tai_khoan(db)

@router.get("/danh-sach-tai-khoan",response_model=DanhSachTaiKhoanOut)
def danh_sach_tai_khoan(
    tu_khoa:Optional[str]=None,
    ma_vai_tro:Optional[str]=None,
    bo_qua:int=Query(0,ge=0),
    gioi_han:int=Query(20,ge=1,le=100),
    db:Session=Depends(get_db),
    admin=Depends(REQUIRE_ADMIN), 
    
):
    return tai_khoan_service.danh_sach_tai_khoan(db,tu_khoa,ma_vai_tro,bo_qua,gioi_han)

@router.post("/tao-tai-khoan",response_model=TaiKhoanOut)
def tao_account(du_lieu:TaoTaiKhoanInput,db:Session=Depends(get_db),admin=Depends(REQUIRE_ADMIN)):
    return tai_khoan_service.tao_tai_khoan(db,du_lieu)

@router.patch("/sua-tai-khoan/{ma_nguoi_dung}",response_model=TaiKhoanOut)
def sua_account(ma_nguoi_dung:str, du_lieu:SuaTaiKhoanInput, db:Session=Depends(get_db), admin=Depends(REQUIRE_ADMIN)):
    return tai_khoan_service.sua_tai_khoan(db, ma_nguoi_dung, du_lieu,admin)

@router.delete("/xoa-tai-khoan/{ma_nguoi_dung}")
def xoa_account(ma_nguoi_dung:str,db:Session=Depends(get_db),admin=Depends(REQUIRE_ADMIN)):
    tai_khoan_service.xoa_tai_khoan(db,ma_nguoi_dung,admin)
    return {"message":"Đã xóa tài khoản"}