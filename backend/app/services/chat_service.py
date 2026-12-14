
import json

from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.core.config import settings
from app.ai.gemini_client import generate
from app.ai.query_router import phan_loai_cau_hoi
from app.models import PhienHoiThoai, SinhVien, TinNhan
from app.rag.prompt import build_prompt
from app.rag.retriever import retrieve
from app.services.student_service import get_thong_tin_sinh_vien

SO_TIN_GAN_DAY=6
def _ma_sinh_vien(db:Session,user)->str:
    sv=db.get(SinhVien,user.MaNguoiDung)
    if sv is None:
        raise HTTPException(status_code=404,detail="Sinh viên không tồn tại")
    return sv.MaSinhVien

def _tin_nhan_theo_thu_tu(db: Session, ma_phien_hoi_thoai: int) -> list[TinNhan]:
    return (
        db.query(TinNhan)
        .filter(TinNhan.MaPhienHoiThoai == ma_phien_hoi_thoai)
        .order_by(TinNhan.MaTinNhan)      # id tự tăng nên cũng là thứ tự thời gian
        .all()
    )

def _lay_hoac_tao_phien_hoi_thoai(db:Session,ma_sinh_vien:str,ma_phien_hoi_thoai:int|None,cau_hoi:str):
    if ma_phien_hoi_thoai is not None:
        phien_hoi_thoai = db.get(PhienHoiThoai, ma_phien_hoi_thoai)
        if phien_hoi_thoai and phien_hoi_thoai.MaSinhVien==ma_sinh_vien:
            return phien_hoi_thoai

    phien_hoi_thoai = PhienHoiThoai(MaSinhVien=ma_sinh_vien,ChuDeHoiThoai=cau_hoi[:255])
    db.add(phien_hoi_thoai)
    db.flush()
    
    return phien_hoi_thoai

def _lich_su_cau_hoi(db: Session, ma_phien: int) -> str:
    ds = _tin_nhan_theo_thu_tu(db, ma_phien)[-SO_TIN_GAN_DAY:]   # cắt trên DANH SÁCH
    dong = []
    for t in ds:
        ten = "Sinh viên" if t.NguoiGui == "SINHVIEN" else "Trợ lý"
        dong.append(f"{ten}: {t.NoiDung}")
    return "\n".join(dong)


def danh_sach_phien_hoi_thoai(db: Session, user) -> list[dict]:
    rows = (
        db.query(PhienHoiThoai)
        .filter(PhienHoiThoai.MaSinhVien == _ma_sinh_vien(db, user))
        .order_by(PhienHoiThoai.MaPhienHoiThoai.desc())
        .all()
    )
    return [{"ma_phien": r.MaPhienHoiThoai, "chu_de": r.ChuDeHoiThoai, "thoi_gian_tao": r.ThoiGianTao} for r in rows]

def xem_phien(db: Session, user, ma_phien_hoi_thoai: int) -> list[dict]:
    phien = db.get(PhienHoiThoai, ma_phien_hoi_thoai)
    if not phien or phien.MaSinhVien != _ma_sinh_vien(db, user):
        raise HTTPException(status_code=404, detail="Phiên hội thoại không tồn tại")
    tin_nhan = _tin_nhan_theo_thu_tu(db, ma_phien_hoi_thoai)
    ket_qua = []
    for tin in tin_nhan:
        metadata = json.loads(tin.NguonNoiDung) if tin.NguonNoiDung else []
        if isinstance(metadata, dict):
            nguon = metadata.get("nguon", [])
            nhom = metadata.get("nhom")
        else:
            nguon = metadata
            nhom = None
        ket_qua.append(
            {
                "nguoi_gui": tin.NguoiGui,
                "noi_dung": tin.NoiDung,
                "nguon": nguon if isinstance(nguon, list) else [],
                "nhom": nhom,
                "thoi_gian": tin.ThoiGianGui,
            }
        )
    return ket_qua
def _loc_nguon_hien_thi(chunks: list) -> list:
    """Bỏ nguồn trùng (cùng file + cùng trang), giữ tối đa SO_NGUON_HIEN_THI nguồn gần nhất."""
    da_gap = set()
    ket_qua = []
    for c in chunks:  # chunks đã xếp từ gần nhất -> xa nhất
        khoa = (c.get("doc_id"), c.get("trang"))
        if khoa in da_gap:
            continue
        da_gap.add(khoa)
        ket_qua.append(
            {
                "ma_tai_lieu": c.get("doc_id"),
                "ten_file": c.get("ten_file"),
                "danh_muc": c.get("danh_muc"),
                "doan": c.get("chunk"),
                "trang": c.get("trang"),
                "trich_doan": c.get("noi_dung"),
            }
        )
        if len(ket_qua) >= settings.SO_NGUON_HIEN_THI:
            break
    return ket_qua

def _ngu_canh_tai_lieu(cau_hoi:str,lich_su:str=""):
   
    chunks=retrieve(cau_hoi)
    ngu_canh = "\n\n".join(f"[{c['ten_file']}]{c['noi_dung']}" for c in chunks)
    nguon = [
        {
            "ma_tai_lieu": c.get("doc_id"),
            "ten_file": c.get("ten_file"),
            "danh_muc": c.get("danh_muc"),
            "doan": c.get("chunk"),
            "trang": c.get("trang"),
            "trich_doan": c.get("noi_dung"),
        }
        for c in chunks
    ]
    return ngu_canh, nguon

def _answer_rag_llm(cau_hoi:str,lich_su:str=""):
    tai_lieu,nguon=_ngu_canh_tai_lieu(cau_hoi,lich_su)
    ngu_canh=f"Tài liệu nhà trường:\n{tai_lieu}"
    return generate(build_prompt(cau_hoi,ngu_canh,lich_su)),nguon
    
    
def _answer_csdl_rag_llm(db:Session,user,cau_hoi:str,lich_su:str=""):
    du_lieu_sinh_vien=get_thong_tin_sinh_vien(db,user)
    tai_lieu,nguon=_ngu_canh_tai_lieu(cau_hoi,lich_su)
    ngu_canh=f"Dữ liệu sinh viên:\n{du_lieu_sinh_vien}\n\n Tài liệu nhà trường:\n{tai_lieu}"
    return generate(build_prompt(cau_hoi,ngu_canh,lich_su)),nguon

def _answer_csdl(db:Session,user,cau_hoi:str,lich_su:str=""):
    du_lieu_sinh_vien=get_thong_tin_sinh_vien(db,user)
    ngu_canh=f"dữ liệu sinh viên:{du_lieu_sinh_vien}"
    return generate(build_prompt(cau_hoi,ngu_canh,lich_su)),[]

def _luu_tin_nhan(
    db,
    tin_nhan,
    ma_phien_hoi_thoai,
    nguon,
    nhom,
    cau_tra_loi,
    chu_de,
    phien_moi: bool,
):
    if phien_moi:
        phien = db.get(PhienHoiThoai, ma_phien_hoi_thoai)
        if phien is None:
            raise HTTPException(status_code=404, detail="Phiên hội thoại không tồn tại")
        phien.ChuDeHoiThoai = chu_de

    metadata = json.dumps(
        {"nhom": nhom, "nguon": nguon}, ensure_ascii=False
    )
    db.add(
        TinNhan(
            MaPhienHoiThoai=ma_phien_hoi_thoai,
            NguoiGui="SINHVIEN",
            NoiDung=tin_nhan,
            NguonNoiDung=metadata,
        )
    )
    db.add(
        TinNhan(
            MaPhienHoiThoai=ma_phien_hoi_thoai,
            NguoiGui="TROLY",
            NoiDung=cau_tra_loi,
            NguonNoiDung=metadata,
        )
    )
    db.commit()

def chat(db,user,cau_hoi,ma_phien_hoi_thoai:int|None=None):
    phien_hoi_thoai=_lay_hoac_tao_phien_hoi_thoai(db,_ma_sinh_vien(db,user),ma_phien_hoi_thoai,cau_hoi)
    lich_su=_lich_su_cau_hoi(db,phien_hoi_thoai.MaPhienHoiThoai)
    nhom,chu_de=phan_loai_cau_hoi(cau_hoi,lich_su)
    phien_moi=not lich_su
    nguon=[]
    print("[ROUTER]", nhom, "|", chu_de, "|", cau_hoi)
    if nhom=="RAG_LLM":
        cau_tra_loi,nguon=_answer_rag_llm(cau_hoi,lich_su)
    elif nhom=="CSDL":
        cau_tra_loi,nguon=_answer_csdl(db,user,cau_hoi,lich_su)
    elif nhom=="CSDL_RAG_LLM":
        cau_tra_loi,nguon=_answer_csdl_rag_llm(db,user,cau_hoi,lich_su)
    elif nhom=="KHONG_XAC_DINH":
        cau_tra_loi="Xin lỗi, tôi không thể trả lời câu hỏi này."
        nguon=[]

    _luu_tin_nhan(
        db,
        cau_hoi,
        phien_hoi_thoai.MaPhienHoiThoai,
        nguon,
        nhom,
        cau_tra_loi,
        chu_de,
        phien_moi,
    )
    return {"ma_phien_hoi_thoai": phien_hoi_thoai.MaPhienHoiThoai,
            "cau_tra_loi": cau_tra_loi, "nguon": nguon, "nhom": nhom}




   
