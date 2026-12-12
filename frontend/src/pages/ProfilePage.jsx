import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import KhoiLienHe from "./profile/KhoiLienHe";
import KhoiMatKhau from "./profile/KhoiMatKhau";
import { layHoSo } from "../api/profile";
import "./ProfilePage.css";
import client from "../api/client";
import { useAuth } from "../context/AuthContext";
import UserMenu from "../components/UserMenu";

function KhoiXem({ tieuDe, dong }) {
  return (
    <section className="pf-khoi">
      <h2>{tieuDe}</h2>
      <dl className="pf-luoi">
        {dong.map(([nhan, giaTri]) => (
          <div key={nhan}>
            <dt>{nhan}</dt>
            <dd>{giaTri || "-"}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

function dinhDangNgay(v) {
  const d = new Date(v);
  return v && !Number.isNaN(d.getTime()) ? d.toLocaleDateString("vi-VN") : "";
}

export default function ProfilePage() {
  const [hs, setHs] = useState(null);
  const { token, role, dangXuat } = useAuth();
  const [loi, setLoi] = useState("");
  const [isOpenMenu, setIsOpenMenu] = useState(false);
  const [name, setName] = useState("");
  const onDong = () => setIsOpenMenu(false);
  useEffect(() => {
    layHoSo()
      .then(setHs)
      .catch(() => setLoi("không tải được hồ sơ"));
  }, []);
  function handleUserMenuClick() {
    setIsOpenMenu((isOpen) => !isOpen);
  }
  useEffect(() => {
    if (!token) return;
    client
      .get("auth/me")
      .then(({ data }) => {
        setName(data.TenNguoiDung);
      })
      .catch(() => setName(""));
  }, [token]);
  return (
    <div className="pf-trang">
      <header className="pf-header">
        <Link to="/" className="pf-quay-ve">
          ← Trang chủ
        </Link>
        <h1 className="pf-header-tieu-de">Thông tin sinh viên</h1>
        <div className="pf-header-phai">
                   
            <div className="user-menu-container">
              <button
                type="button"
                className="user-menu-trigger"
                onClick={handleUserMenuClick}
                aria-expanded={isOpenMenu}
                aria-haspopup="true"
              >
                <i className="fa-solid fa-circle-user"></i>
                <span>{name}</span>
              </button>
              {isOpenMenu && <UserMenu onClose={onDong} />}
            </div>
        </div>
      </header>

      <main className="pf-noi-dung">
        <div className="pf">
          {loi && <div className="pf-loi">{loi}</div>}
          {!hs && !loi && <p>Đang tải</p>}
          {hs && (
            <>
              <KhoiXem
                tieuDe="Thông tin cá nhân"
                dong={[
                  ["Mã sinh viên", hs.ma_sinh_vien],
                  ["Họ tên", hs.ten_sinh_vien],
                  ["Ngày sinh", dinhDangNgay(hs.ngay_sinh)],
                  ["Giới tính", hs.gioi_tinh],
                ]}
              />
              <KhoiXem
                tieuDe="Thông tin học tập"
                dong={[
                  ["Mã lớp sinh hoạt", hs.ten_lop_sinh_hoat],
                  ["Ngành học", hs.ten_nganh],
                  ["Khóa học", hs.khoa_hoc],
                  ["Chương trình đào tạo", hs.chuong_trinh_dao_tao],
                  ["Trạng thái học tập", hs.trang_thai_hoc_tap],
                ]}
              />
              <KhoiLienHe hoSo={hs} onLuu={setHs} />
              <KhoiMatKhau />
            </>
          )}
        </div>
      </main>
    </div>
  );
}
