from app.core.database import Base
from app.models.user import VaiTro, NguoiDung, NguoiDung_VaiTro
from app.models.academic import Khoa, Nganh, BacDaoTao, ChuongTrinhDaoTao, HocVi, GiangVien
from app.models.course import LoaiMonHoc, MonHoc, ChuongTrinhDaoTao_MonHoc, LoaiNhomHocPhan, DieuKienMonHoc, HocKy, LopHocPhan
from app.models.student import LopSinhHoat, SinhVien, SinhVien_LopHocPhan, ChucVu, SinhVien_ChucVu
from app.models.chat import PhienHoiThoai, TinNhan, DanhGiaHeThong