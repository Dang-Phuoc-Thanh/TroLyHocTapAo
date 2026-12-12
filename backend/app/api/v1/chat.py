from fastapi import APIRouter, Depends,HTTPException

from app.core.security import REQUIRE_STUDENT,get_current_user
from app.schemas.chat import ChatInput, ChatOutput
from app.services import chat_service
from sqlalchemy.orm import Session
from app.core.database import get_db

router =APIRouter()

@router.post("/chat",response_model=ChatOutput)
def chat(input:ChatInput,db:Session = Depends(get_db),current_user=Depends(REQUIRE_STUDENT)):
    try:
        return chat_service.chat(db,current_user,input.cau_hoi,input.ma_phien_hoi_thoai)
    except RuntimeError:
        raise HTTPException(status_code=503, detail=str("Trợ lý đang quá tải, vui lòng thử lại sau"))

@router.get("/sessions")
def get_sessionz(db:Session=Depends(get_db),current_user=Depends(REQUIRE_STUDENT)):
    return chat_service.danh_sach_phien_hoi_thoai(db,current_user)

@router.get("/session/{ma_phien_hoi_thoai}")
def get_session_by_id(ma_phien_hoi_thoai:int,db:Session=Depends(get_db),current_user=Depends(REQUIRE_STUDENT)):
    return chat_service.xem_phien(db,current_user,ma_phien_hoi_thoai)


