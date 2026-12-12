from fastapi import HTTPException
from sqlalchemy import func
from app.models import DanhGiaHeThong
from sqlalchemy.orm import Session
from datetime import datetime
from app.schemas.danh_gia import DanhGiaAdminOutput,DanhGiaInput,DanhGiaOutput
from app.models.student import SinhVien



def tao_danh_gia(db:Session,user,du_lieu:DanhGiaInput)->DanhGiaOutput:
    sv=db.get(SinhVien,user.MaNguoiDung)
    if sv is None:
        raise HTTPException(403,"sinh viên không tồn tại")
    danh_gia=DanhGiaHeThong(
        MaSinhVien=sv.MaSinhVien,
        DiemTraiNghiem=du_lieu.DiemTraiNghiem,
        DiemTocDoPhanHoi=du_lieu.DiemTocDoPhanHoi,
        NoiDungGopY=du_lieu.NoiDungGopY,
        ThoiGianDanhGia=datetime.now()
    )
    db.add(danh_gia)
    db.commit()
    db.refresh(danh_gia)
    return DanhGiaOutput.model_validate(danh_gia)

def danh_gia_cua_toi(db:Session,user)->list[DanhGiaOutput]:
    danh_sach=(db.query(DanhGiaHeThong)
    .filter(DanhGiaHeThong.MaSinhVien==user.MaNguoiDung)
    .order_by(DanhGiaHeThong.MaDanhGia.desc())
    .all()
    )
    return [DanhGiaOutput.model_validate(danh_gia) for danh_gia in danh_sach]

def tong_hop_danh_gia(db:Session)->dict:
    tong_hop=(db.query(func.avg(DanhGiaHeThong.DiemTraiNghiem),
              func.avg(DanhGiaHeThong.DiemTocDoPhanHoi),
              func.count(DanhGiaHeThong.MaDanhGia)).one()
    )
    ds=(db.query(DanhGiaHeThong,SinhVien.TenSinhVien)
        .outerjoin(SinhVien,DanhGiaHeThong.MaSinhVien==SinhVien.MaSinhVien)
        .order_by(DanhGiaHeThong.MaDanhGia.desc())
        .all()
    )
    return {
            "Số Lượng":tong_hop[2],
            "Điểm trải nghiệm:":round(float(tong_hop[0]),2) if tong_hop[0] is not None else None,
            "Điểm tốc độ phản hồi":round(float(tong_hop[1]),2) if tong_hop[1] is not None else None,
            "Danh sách":[
                {
                    "Mã đánh giá":danh_gia.MaDanhGia,
                    "Mã sinh viên": danh_gia.MaSinhVien,
                    "Tên sinh viên": ten_sinh_vien,
                    "Điểm tốc độ phản hồi":danh_gia.DiemTocDoPhanHoi,
                    "Điểm trải ngiệm":danh_gia.DiemTraiNghiem,
                    "Nội dung góp ý":danh_gia.NoiDungGopY,
                    "Thời gian":danh_gia.ThoiGianDanhGia.strftime("%Y-%m-%d"),
                } for danh_gia,ten_sinh_vien in ds
            ]
        }
               
def danh_sach_danh_gia(db:Session)->list[DanhGiaOutput]:
    ds=db.query(DanhGiaHeThong).order_by(DanhGiaHeThong.MaDanhGia.desc()).all()
    return [DanhGiaOutput.model_validate(danh_gia) for danh_gia in ds]