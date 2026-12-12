# CLAUDE.md – Trợ lý học tập ảo cho sinh viên (đồ án tốt nghiệp)

## Cách làm việc với người dùng (QUAN TRỌNG)
- Trả lời bằng **tiếng Việt**, hướng dẫn **từng bước**, giải thích file/thư mục đó để làm gì.
- Người dùng tự gõ code vào từng file để hiểu cấu trúc: khi sửa, nói rõ **file nào, dòng/hàm nào**, đưa code đầy đủ có thể chép.
- Khi có lỗi, người dùng dán traceback hoặc ảnh. Đọc **dòng cuối** của traceback trước; yêu cầu dán thêm khi cần.
- Môi trường: **Windows, CMD, VS Code**, Python 3.13, MariaDB qua XAMPP/phpMyAdmin.
- Không tạo bản sao giao diện trang đăng nhập/trang chủ của website thật của trường. Làm giao diện theo thương hiệu riêng của dự án.

## Công nghệ
- **Frontend:** React + Vite (JavaScript, không dùng TypeScript), react-router-dom, axios, Oxlint, Font Awesome. Sắp dùng `recharts` cho biểu đồ.
- **Backend:** FastAPI, Pydantic v2, SQLAlchemy + pymysql, JWT.
- **CSDL:** MySQL/MariaDB, tên database `trolyhoctap_DB`.
- **AI/RAG:** Google Gemini (chat + embedding), ChromaDB, OCR PDF scan bằng Gemini.

## Chạy dự án
- Backend (trong thư mục `backend`, bật `.venv`):
  `python -m uvicorn app.main:app --reload --port 8000`
- Frontend (trong thư mục `frontend`): `npm run dev` (cổng 5173)
- Swagger: `http://127.0.0.1:8000/docs`. Tiền tố API: `/api/v1`.
- Script chạy dạng module từ `backend`: `python -m scripts.<tên_file>`.
- Import trong backend luôn bắt đầu bằng `app.` (ví dụ `from app.models import SinhVien`).

## Cấu trúc thư mục
- `backend/app/core` cấu hình, database, bảo mật (băm mật khẩu, JWT)
- `backend/app/models` model SQLAlchemy (`user.py`, `student.py`, `academic.py`, `course.py`, `chat.py`, `document.py`)
- `backend/app/schemas` Pydantic (dữ liệu vào/ra API)
- `backend/app/api/v1` các router
- `backend/app/services` nghiệp vụ (`chat_service`, `student_service`, `tai_khoan_service`, `profile_service`...)
- `backend/app/ai` `gemini_client.py`, `query_router.py` (phân loại RAG / API / HYBRID / CHITCHAT)
- `backend/app/rag` `loader`, `cleaner`, `chunker`, `embedder`, `indexer`, `vector_store`, `retriever`, `prompts`
- `frontend/src` `api/` (gọi backend + chuẩn hóa dữ liệu), `components/`, `context/` (AuthContext), `hooks/`, `pages/` (kèm `pages/admin/`, `pages/profile/`), `utils/`, `constants.js`

## Quy ước đặt tên (đã thống nhất)
| Chỗ dùng | Kiểu | Ví dụ |
|---|---|---|
| Bảng, cột DB, thuộc tính **model SQLAlchemy** | PascalCase | `SinhVien`, `MaNguoiDung`, `nd.TinhTrang` |
| Hàm/biến Python, thuộc tính **schema Pydantic**, khóa JSON | snake_case | `lay_ho_so`, `du_lieu.mat_khau_moi`, `"ma_nguoi_dung"` |
| Hàm bắt đầu `_` | hàm nội bộ của file | `_sang_output` |
| Class | PascalCase | `TaiKhoanOut` |
| JS: biến/hàm | camelCase | `layDanhSachTaiKhoan` |
| Component, page | PascalCase | `TaiKhoanPanel` |
| Hook | `useXxx` | `useDongKhiBamNgoai` |
| CSS class | kebab-case có tiền tố theo trang | `ad-` admin, `ct-`/`chat-` chat, `pf-` profile, `md-` modal, `lg-` login, `ss-` slideshow |

## Quy tắc kỹ thuật hay sai (đã gặp nhiều lần)
- Model dùng **PascalCase** (`nd.MaNguoiDung`), không viết `nd.ma_nguoi_dung`.
- `NguoiDung_VaiTro` là **`Table`**: cột truy cập qua `.c` (`NguoiDungVaiTro.c.MaVaiTro`), thêm/xóa bằng `db.execute(Table.insert()/delete()...)`, không dùng `db.query(Table)`.
- Khóa ngoại truyền **giá trị khóa** (`phien.MaPhienHoiThoai`), không truyền cả đối tượng.
- Khi tách kết quả truy vấn nhiều bảng, thứ tự biến phải **đúng thứ tự trong `db.query(...)`**.
- Pydantic v2: trường tùy chọn phải có `= None` (`Optional[str] = None`). Dữ liệu body khai báo `du_lieu: Model` (không phải `du_lieu=Model`).
- PATCH dùng `model_dump(exclude_unset=True)`; schema input dùng `extra="forbid"`.
- Lỗi 500 ở backend hiện trên trình duyệt như lỗi **CORS**: xem traceback ở terminal uvicorn hoặc thử trong `/docs`.
- `raise` chỉ dùng cho ngoại lệ (`HTTPException`), không dùng `raise None`. Không có dữ liệu thì `return None`.
- Đường dẫn trong `frontend/src/api/*.js` phải khớp **đúng đường dẫn và method trong Swagger** (route admin của người dùng đặt tên riêng, ví dụ `/admin/danh-sach-tai-khoan`, `/admin/sua-tai-khoan/{ma}`).
- Frontend: hook gọi trong component và **trước** mọi `return` sớm; `<a>` không đặt trong `<Link>`.

## Mô hình dữ liệu (tóm tắt)
- Đăng nhập: `NguoiDung` (`MaNguoiDung`, `MatKhau` bcrypt, `TinhTrang` = "Hoạt động" | "Khóa", `GhiChu`); `VaiTro` (`ADMIN`, `STUDENT`, `TEACHER`) qua bảng `NguoiDung_VaiTro`.
- Đào tạo: `Khoa` → `Nganh` → `BacDaoTao` (mã `CNxx` Cử nhân, `KSxx` Kỹ sư, `DH15`, `KS16`) → `ChuongTrinhDaoTao` (ví dụ `22CNTTKS`); `ChuongTrinhDaoTao_MonHoc` (học kỳ đề xuất, loại học phần).
- Học phần: `MonHoc` (`MH001`...), `DieuKienMonHoc`, `LoaiMonHoc`, `LoaiNhomHocPhan` (**`LNHP04` = Tích lũy chứng chỉ**, ví dụ Giáo dục thể chất: không tính điểm/tín chỉ tích lũy, không liệt kê là "chưa hoàn thành"), `HocKy` (mã `122` = HK1 năm 22-23, `222` = HK2, `322` = HK3/hè, `100` = học kỳ ngoại ngữ đầu vào), `LopHocPhan` (mã lấy từ bảng điểm thật, ví dụ `122NN120`).
- Người: `SinhVien` (`MaSinhVien` = `MaNguoiDung`, 14 ký tự), `GiangVien`, `LopSinhHoat`, `SinhVien_LopHocPhan` (điểm số, điểm chữ), `ChucVu`, `SinhVien_ChucVu`.
- Chat/hệ thống: `PhienHoiThoai`, `TinNhan` (`NguoiGui` = `SINHVIEN` | `TROLY`, `NguonNoiDung` JSON), `DanhGiaHeThong`, `TaiLieu`.
- Thang điểm 4 trong `student_service.py`: A=4.0 ... F=0; GPA lấy lần học điểm cao nhất của mỗi môn.

## Luồng chat
1. `POST /api/v1/chat {cau_hoi, ma_phien_hoi_thoai}` → `chat_service.chat`.
2. `query_router` phân loại: **RAG** (tra quy chế/chương trình đào tạo trong ChromaDB), **API** (dữ liệu cá nhân từ MySQL qua `student_service`), **HYBRID**, **CHITCHAT**.
3. Gọi Gemini với prompt gồm lịch sử, ngữ cảnh RAG, dữ liệu cá nhân; lưu tin nhắn và nguồn vào MySQL.
4. Nguồn tham khảo hiển thị cho sinh viên: tên file, **số trang**, đoạn trích; có nút xem ảnh trang gốc (`GET /api/v1/tai-lieu/{ma}/trang/{n}.png`, dựng bằng PyMuPDF). Phần số trang yêu cầu nạp lại tài liệu sau khi sửa `loader`/`indexer`/`vector_store`.

## Dữ liệu mẫu
- File `seed_demo.sql` (INSERT IGNORE): chạy trong phpMyAdmin. Mật khẩu tất cả tài khoản mẫu: **12345678**.
- Tài khoản demo chính: sinh viên **22115053122246** (bảng điểm thật, chương trình `22CNTTKS`, đang học HK 126). Giảng viên mẫu `GV001`...`GV010`; hai tài khoản sinh viên cuối bị khóa để thử chức năng khóa.

## Tiến độ
- **Xong:** đăng nhập JWT + phân quyền, nạp tài liệu vào ChromaDB, chat RAG có lịch sử và phân loại câu hỏi, trang chủ, trang chat kiểu Gemini, đánh giá hệ thống, trang hồ sơ sinh viên (sửa liên hệ, đổi mật khẩu), trang admin (tài liệu, đánh giá, quản lý tài khoản: thêm/sửa/khóa/xóa/gán vai trò).
- **Đang làm:** hiển thị nguồn kèm số trang và ảnh trang gốc; sửa CSS trang Tài khoản; `student_service` loại học phần chứng chỉ khỏi thống kê.
- **Cần làm:**
  - Trang Thống kê dạng biểu đồ (recharts: thẻ số liệu, biểu đồ đường theo ngày, tròn theo nhóm câu hỏi, cột theo điểm đánh giá).
  - Chặn tài khoản bị khóa: lúc đăng nhập trả 403, và trong dependency lấy user hiện tại trả 401.
  
