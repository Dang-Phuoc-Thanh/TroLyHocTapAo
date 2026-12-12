import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { VAI_TRO } from "../constants";
import "./HomePage.css";
import client from "../api/client";
import UserMenu from "../components/UserMenu";
import ChatFab from "../components/ChatFab";
import logo from "../images/logo.jpg";
import banner1 from "../images/banner1.jpg";
import banner2 from "../images/banner2.jpg";
import banner3 from "../images/banner3.jpg";
import banner4 from "../images/banner4.jpg";

const banners = [banner1, banner2, banner3, banner4];

export default function HomePage() {
  const { token, role, dangXuat } = useAuth();
  const [name, setName] = useState("");
  const [activeBanner, setActiveBanner] = useState(0);
  const isLoggedIn = Boolean(token);
  const [isOpenMenu, setIsOpenMenu] = useState(false);
  const onDong = () => setIsOpenMenu(false);

  useEffect(() => {
    const intervalId = window.setInterval(() => {
      setActiveBanner((currentBanner) => (currentBanner + 1) % banners.length);
    }, 5000);

    return () => window.clearInterval(intervalId);
  }, []);

  useEffect(() => {
    if (!token) return;
    client
      .get("auth/me")
      .then(({ data }) => {
        setName(data.TenNguoiDung);
      })
      .catch(() => setName(""));
  }, [token]);
  function handleUserMenuClick() {
    setIsOpenMenu((isOpen) => !isOpen);
  }
  return (
    <div className="home-page">
      <div className="top-nav">
        <ul>
          <div className="left-li">
            <li>
              <a href="">
                <i className="far fa-newspaper"></i>
                <span>Tin tức và sự kiện</span>
              </a>
            </li>
            <li>
              <a href="">
                <i className="fa-regular fa-bell"></i>
                <span>Thông báo</span>
              </a>
            </li>
            <li>
              <a href="">
                <i className="fa-solid fa-folder-open"></i>
                <span>Văn bản - Biểu mẫu</span>
              </a>
            </li>
            <li>
              <a href="">
                <i className="fa-solid fa-book"></i>
                <span>Quy chế - Văn bản</span>
              </a>
            </li>
            <li>
              <a href="">
                <i className="fa-solid fa-file"></i>
                <span>Quy định PLO</span>
              </a>
            </li>
          </div>
          <div className="right-li">
            {isLoggedIn ? (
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
            ) : (
              <Link to="/login">
                <i className="fa-solid fa-right-to-bracket"></i>
                <span>Đăng nhập</span>
              </Link>
            )}
          </div>
        </ul>
      </div>
      <header>
        <img src={logo} alt="Logo Trường Đại học Sư phạm Kỹ thuật" />
        <div className="">
          <h1>ĐẠI HỌC ĐÀ NẴNG </h1>
          <h1>TRƯỜNG ĐẠI HỌC SƯ PHẠM KỸ THUẬT</h1>
          <h1>HỆ THỐNG QUẢN LÝ ĐÀO TẠO</h1>
        </div>
      </header>
      <main>
        <nav>
          <ul>
            <div className="left-nav">
              <li>
                <a href="">
                  <i className="fa-solid fa-house"></i>
                  <span>Trang chủ</span>
                </a>
              </li>
              <li>
                <a href="">Chương trình đào tạo</a>
              </li>
              <li>
                <a href="">Đào tạo</a>
              </li>
              <li>
                <a href="">Khảo thí và DBCL</a>
              </li>
              <li>
                <a href="">Kế hoạch đào tạo</a>
              </li>
              <li>
                <a href="">Liên hệ</a>
              </li>
            </div>
            <div className="right-nav">
              <button>
                <i className="fa-solid fa-magnifying-glass"></i>
              </button>
            </div>
          </ul>
        </nav>
        <div className="banner" aria-label="Banner giới thiệu">
          <img
            key={activeBanner}
            src={banners[activeBanner]}
            alt={`Banner giới thiệu ${activeBanner + 1}`}
          />
        </div>
        <div className="section">
          <div className="box">
            <div className="box1">
              <a href="">
                <div className="box-top">
                  <svg viewBox="0 0 24 24" aria-hidden="true">
                    <circle cx="12" cy="7" r="3"></circle>
                    <path d="M4.5 20.5v-1.2c0-3.1 2.5-5.6 5.6-5.6h3.8c3.1 0 5.6 2.5 5.6 5.6v1.2h-15Z"></path>
                    <path d="m10.3 14 1.7 1.6 1.7-1.6 1 5.1-2.7-1.4-2.7 1.4 1-5.1Z"></path>
                  </svg>
                </div>
                <div className="box-bottom">
                  <span className="box-title">GIẢNG VIÊN - CÁN BỘ</span>
                  <span className="box-arrow">
                    <i className="fa-solid fa-arrow-right"></i>
                  </span>
                </div>
              </a>
            </div>
            <div className="box2">
              <a href="">
                <div className="box-top">
                  <svg viewBox="0 0 24 24" aria-hidden="true">
                    <circle cx="12" cy="12.2" r="2.5"></circle>
                    <path d="M6.5 20.5v-1c0-2.3 2.4-4.1 5.5-4.1s5.5 1.8 5.5 4.1v1h-11Z"></path>
                    <path d="m2 7 10-3.5L22 7l-10 3.5L2 7Z"></path>
                    <path d="M5 8.2v3.1c4.3 2.6 9.7 2.6 14 0V8.2l-7 2.5-7-2.5Z"></path>
                    <path d="M21 7v5"></path>
                  </svg>
                </div>
                <div className="box-bottom">
                  <span className="box-title">SINH VIÊN</span>
                  <span className="box-arrow">
                    <i className="fa-solid fa-arrow-right"></i>
                  </span>
                </div>
              </a>
            </div>
            <div className="box3">
              <a href="">
                <div className="box-top">
                  <svg viewBox="0 0 24 24" aria-hidden="true">
                    <path d="M1.5 20v-1.2c0-2.7 2.1-4.8 4.8-4.8h2.4c2.7 0 4.8 2.1 4.8 4.8V20h-12Z"></path>
                    <path d="M10.5 20v-1.2c0-2.7 2.1-4.8 4.8-4.8h2.4c2.7 0 4.8 2.1 4.8 4.8V20h-12Z"></path>
                    <circle cx="7.5" cy="8.5" r="3.2"></circle>
                    <circle cx="16.5" cy="8.5" r="3.2"></circle>
                  </svg>
                </div>
                <div className="box-bottom">
                  <span className="box-title">PHỤ HUYNH SINH VIÊN</span>
                  <span className="box-arrow">
                    <i className="fa-solid fa-arrow-right"></i>
                  </span>
                </div>
              </a>
            </div>
          </div>
        </div>
      </main>
      <ChatFab />
    </div>
  );
}
