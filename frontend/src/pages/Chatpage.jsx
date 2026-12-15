import { useCallback, useEffect, useState, useRef } from "react";
import { useAuth } from "../context/AuthContext";
import "./ChatPage.css";
import { guiCauHoi, layChiTietPhien, layDanhSachPhien } from "../api/chat";
import { useNavigate } from "react-router-dom";
import DanhGiaModal from "../components/DanhGiaModal";
import Modal from "../components/Modal";
import UserMenuChat from "../components/UserMenuChat";
import useDongKhiBamNgoai from "../hooks/useDongKhiBamNgoai";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import "katex/dist/katex.min.css";
const GOI_Y = [
  "GPA của tôi là bao nhiêu?",
  "Tôi còn thiếu bao nhiêu tín chỉ để tốt nghiệp?",
  "Tôi đang học những môn nào?",
];
const NHOM_CO_RAG = ["RAG_LLM", "CSDL_RAG_LLM"];
// Đổi công thức dạng \[...\] và \(...\) sang $$...$$ và $...$ để remark-math hiểu
function chuanHoaCongThuc(vanBan) {
  if (!vanBan) return "";
  return vanBan
    .replace(/\\\[([\s\S]*?)\\\]/g, (_, ct) => `$$${ct}$$`)
    .replace(/\\\(([\s\S]*?)\\\)/g, (_, ct) => `$${ct}$`);
}
export default function ChatPage() {
  const { dangXuat } = useAuth();
  const navigate = useNavigate();

  const [phien, setPhien] = useState([]); //danh sách lịch sử phiên(mã phiên , ten)
  const [maPhien, setMaPhien] = useState(null);
  const [tinNhan, setTinNhan] = useState([]);
  const [cauHoi, setCauHoi] = useState("");
  const [dangGui, setDangGui] = useState(false);
  const [nguonMo, setNguonMo] = useState(null);
  const [loi, setLoi] = useState("");
  const [dangTai, setDangTai] = useState(false);
  const [moSb, setMoSb] = useState(() => window.innerWidth > 800);
  const [name] = useState(() => {
    try {
      return localStorage.getItem("name") || "";
    } catch (error) {
      console.error("Không thể lấy tên người dùng từ localStorage", error);
      return "";
    }
  });
  const cuoiRef = useRef(null);
  const [anh,setAnh]=useState(null);
  const [moMenu, setMoMenu] = useState(false);
  const [moDanhGia, setMoDanhGia] = useState(false);
  const menuRef = useRef(null);
  const dongMenu = useCallback(() => {
    setMoMenu(false);
  }, []);
  useDongKhiBamNgoai(menuRef, moMenu, dongMenu); 

  const taiDanhSach = useCallback(async () => {
    try {
      setPhien(await layDanhSachPhien());
      
    } catch {
      console.error("Không tải được danh sách phiên");
    }
  }, []);
  useEffect(() => {
    taiDanhSach();
  }, [taiDanhSach]);

  useEffect(() => {
    cuoiRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [tinNhan, dangGui]);

  async function guiNoiDung(noiDung) {
    const nd = noiDung.trim();
    if (!nd || dangGui || dangTai) return;

    setLoi("");
    setCauHoi("");
    setTinNhan((cu) => [...cu, { vaiTro: "SINHVIEN", noiDung: nd }]);
    setDangGui(true);
    const laPhienMoi = maPhien === null;
    try {
      const kq = await guiCauHoi(nd, maPhien);
      setMaPhien(kq.ma_phien_hoi_thoai);
      setTinNhan((cu) => [
        ...cu,
        {
          vaiTro: "TROLY",
          noiDung: kq.cau_tra_loi,
          nguon: kq.nguon || [],
          nhom: kq.nhom,
        },
      ]);
      if (laPhienMoi) taiDanhSach();
    } catch (err) {
      const detail = err.response?.data?.detail;
      setLoi(
        typeof detail === "string" ? detail : "Gửi câu hỏi không thành công",
      );
    } finally {
      setDangGui(false);
    }
  }
  async function chonPhien(ma) {
    if (ma === undefined || ma === null || ma === "") {
      setLoi("Không xác định được mã phiên hội thoại");
      return;
    }
    if (dangGui || dangTai || ma === maPhien) return;
    setLoi("");
    setDangTai(true);

    try {
      setNguonMo(null);
      setTinNhan(await layChiTietPhien(ma));
      setMaPhien(ma);
    } catch (error) {
      const requestUrl = error?.config?.url
        ? `${error.config.baseURL ?? ""}${error.config.url}`
        : null;
      console.error("Không mở được cuộc trò chuyện", {
        url: requestUrl,
        status: error?.response?.status,
        detail: error?.response?.data?.detail,
        message: error?.message,
      });
      setLoi("Không mở được cuộc trò chuyện này");
    } finally {
      setDangTai(false);
    }
    if (window.innerWidth <= 800) setMoSb(false);
  }
  function chatMoi() {
    if (dangGui) return;
    setMaPhien(null);
    setTinNhan([]);
    setNguonMo(null);
    setLoi("");
  }
  function onKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      guiNoiDung(cauHoi);
    }
  }
  function onDangXuat() {
    dangXuat();

    navigate("/login", { replace: true });
  }
  function handleOpenUserMenuChat() {
    setMoMenu((dangMo) => !dangMo);
  }
  function handleMoDanhGia() {
    setMoMenu(false);
    setMoDanhGia(true);
  }

  return (
    <div className="chat-page">
      <div className={moSb ? "open-sidebar" : "hide-sidebar"}>
        <button
          className="chat-icon"
          onClick={() => setMoSb(false)}
          aria-label="Thu gọn"
        >
          <i className="fa-solid fa-bars"></i>
        </button>
        <button
          className="chat-moi"
          onClick={chatMoi}
          aria-label="Cuộc trò chuyện mới"
        >
          <i className="fa-solid fa-plus"></i>
        </button>

        <div className="chat-nhan">Gần đây</div>
        <ul className="chat-list">
          {phien.length === 0 && (
            <li className="chat-empty">Chưa có cuộc trò chuyện</li>
          )}
          {phien.map((p) => (
            <li key={p.ma}>
              <button
                className={p.ma === maPhien ? "ct-muc ct-muc-bat" : "ct-muc"}
                onClick={() => chonPhien(p.ma)}
                title={p.ten}
              >
                {p.ten}
              </button>
            </li>
          ))}
        </ul>
        
        <div className="ct-sb-chan" ref={menuRef}>
            <button
              className="chat-icon"
              onClick={handleOpenUserMenuChat}
              aria-haspopup="menu"
              aria-expanded={moMenu}
              aria-label="Tài khoản"
            >
              <i className="fa-solid fa-circle-user"></i>
              <span className="ct-name">{name}</span>
            </button>
            {moMenu && (
              <UserMenuChat
                onDong={dongMenu}
                onMoDanhGia={handleMoDanhGia}
                onDangXuat={onDangXuat}
              />
            )}
          </div>
      </div>
      <section className="chat-chinh">
        <header className="chat-header">
          {!moSb && (
            <button
              className="chat-icon"
              onClick={() => setMoSb(true)}
              aria-label="Mở rộng"
            >
              <i className="fa-solid fa-bars"></i>
            </button>
          )}
          <span>Trợ lý học tập ảo</span>
          
        </header>
        <div className="chat-khung">
          <div className="chat-luong">
            {tinNhan.length === 0 && !dangTai && (
              <div className="ct-chao">
                <h1>Xin chào, bạn cần hỗ trợ gì </h1>
                <div className="ct-goiY">
                  {GOI_Y.map((gY, index) => {
                    return (
                      <button key={index} onClick={() => guiNoiDung(gY)}>
                        {gY}
                      </button>
                    );
                  })}
                </div>
              </div>
            )}

            {dangTai && <p className="ct-dang-tai">Đang tải cuộc trò chuyện</p>}
            {tinNhan.map((tn, index) => {
              if (tn.vaiTro === "SINHVIEN") {
                return (
                  <p className="ct-user" key={index}>
                    {tn.noiDung}
                  </p>
                );
              }

              const nguon = Array.isArray(tn.nguon) ? tn.nguon : [];
              const coRag =
                NHOM_CO_RAG.includes(tn.nhom) || (!tn.nhom && nguon.length > 0);
                            // Chỉ nguồn PDF (trang >= 1) mới xem được ảnh trang gốc
              const trangGoc = nguon.find(
                (muc) => muc.ma_tai_lieu != null && muc.trang > 0,
              );

              return (
                <div key={index} className="ct-bot">
                  <div className="ct-av">
                    <i className="fa-solid fa-wand-magic-sparkles"></i>
                  </div>
                  <div className="ct-bot-nd">
                    <div className="ct-van-ban">
                        <div className="markdown">
                          <ReactMarkdown
                            remarkPlugins={[remarkGfm, remarkMath]}
                            rehypePlugins={[rehypeKatex]}
                          >
                            {chuanHoaCongThuc(tn.noiDung)}
                          </ReactMarkdown>
                        </div>
                    </div>
                    {coRag && (
                        <div className="ct-nguon-khoi">
                          <div className="ct-nguon-nut">
                            <button
                              type="button"
                              onClick={() =>
                                setNguonMo((dangMo) => (dangMo === index ? null : index))
                              }
                              aria-expanded={nguonMo === index}
                            >
                              <i className="fa-solid fa-book-open" aria-hidden="true"></i>
                              {nguonMo === index ? "Ẩn nguồn" : "Xem nguồn"}
                              {nguon.length > 0 && ` (${nguon.length})`}
                            </button>
                            <button
                              type="button"
                              onClick={() => trangGoc && setAnh(trangGoc)}
                              disabled={!trangGoc}
                            >
                              <i className="fa-regular fa-file-lines" aria-hidden="true"></i>
                              Xem trang gốc
                            </button>
                        </div>
                          {nguonMo === index && (
                            <div className="ct-nguon">
                              {nguon.length === 0 ? (
                                <p>Không tìm thấy nguồn tài liệu phù hợp cho câu trả lời này.</p>
                              ) : (
                                nguon.map((muc, nguonIndex) => (
                                  <div className="ct-nguon-muc" key={`${index}-${nguonIndex}`}>
                                    <strong>{muc.ten_file || "Tài liệu tham khảo"}</strong>
                                    {muc.danh_muc && <span> · {muc.danh_muc}</span>}
                                    {muc.trang > 0 && <span> · Trang {muc.trang}</span>}
                                    {muc.trich_doan && (
                                      <p className="ct-trich">“{muc.trich_doan}”</p>
                                    )}
                                  </div>
                                ))
                              )}
                            </div>
                          )}
                        </div>
                    )}
                  </div>
                </div>
              );
            })}
            {dangGui && (
              <div className="ct-bot">
                <div className="ct-av">
                  <i className="fa-solid fa-wand-magic-sparkles"></i>
                </div>
                <div className="ct-cham">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            )}
            {loi && <div className="ct-loi">{loi}</div>}
            <div ref={cuoiRef} />
          </div>
        </div>
        <div className="chat-vung-nhap">
          <form
            className="chat-nhap"
            onSubmit={(e) => {
              e.preventDefault();
              guiNoiDung(cauHoi);
            }}
          >
            <textarea
              rows={Math.min(6, cauHoi.split("\n").length)}
              value={cauHoi}
              onChange={(e) => setCauHoi(e.target.value)}
              onKeyDown={onKeyDown}
              placeholder="Nhập câu hỏi của bạn"
              disabled={dangGui}
            />
            <button disabled={dangGui || !cauHoi.trim()} aria-label="Gửi">
              <i className="fa-solid fa-paper-plane"></i>
            </button>
          </form>
          <small>Trợ lý có thể trả lời chưa chính xác </small>
        </div>
      </section>
      {anh && (
        <Modal
          tieuDe={`${anh.ten_file || "Tài liệu"} - trang ${anh.trang}`}
          onDong={() => setAnh(null)}
        >
          <img
            className="ct-anh-trang-goc"
            src={`http://127.0.0.1:8000/api/v1/tai-lieu/${anh.ma_tai_lieu}/trang/${anh.trang}.png?tu_khoa=${encodeURIComponent((anh.trich_doan || "").slice(0, 60))}`}
            alt={`Trang ${anh.trang} của ${anh.ten_file || "tài liệu"}`}
          />
        </Modal>
      )}
      {moDanhGia && <DanhGiaModal onDong={() => setMoDanhGia(false)} />}
    </div>
  );
}
