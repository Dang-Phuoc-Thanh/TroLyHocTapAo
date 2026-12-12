from app.core.database import Base

# Import các model user và phân quyền
from app.models.user import VaiTro, NguoiDung, NguoiDung_VaiTro

# Import các model học thuật, khoa, ngành, giảng viên
from app.models.academic import Khoa, Nganh, BacDaoTao, ChuongTrinhDaoTao, HocVi, GiangVien

# Import các model môn học, học phần
from app.models.course import LoaiMonHoc, MonHoc, ChuongTrinhDaoTao_MonHoc, LoaiNhomHocPhan, DieuKienMonHoc, HocKy, LopHocPhan

# Import các model sinh viên, lớp sinh hoạt, kết quả
from app.models.student import LopSinhHoat, SinhVien, SinhVien_LopHocPhan, ChucVu, SinhVien_ChucVu

# Import các model chat và đánh giá
from app.models.chat import PhienHoiThoai, TinNhan, DanhGiaHeThong

# import model tài liệu
from app.models.document import TaiLieu