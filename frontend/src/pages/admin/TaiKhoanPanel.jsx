import { useCallback, useEffect, useState } from "react";
import {
  layDanhSachTaiKhoan,
  layVaiTro,
  suaTaiKhoan,
  xoaTaiKhoan,
} from "../../api/admin";
import { TINH_TRANG } from "../../constants";
import { layThongTinLoi } from "../../utils/loi";
import Modal from "../../components/Modal";
import TaiKhoanForm from "./TaiKhoanForm";
import AdminPanelHeader from "./AdminPanelHeader";

const MOI_TRANG = 20;

export default function TaiKhoanPanel() {
  const [du, setDu] = useState({ tong: 0, muc: [] });
  const [vaiTro, setVaiTro] = useState([]);
  const [tuKhoaNhap, setTuKhoaNhap] = useState("");
  const [tuKhoa, setTuKhoa] = useState("");
  const [locVaiTro, setLocVaiTro] = useState("");
  const [trang, setTrang] = useState(0);
  const [loi, setLoi] = useState("");
  const [dangMo, setDangMo] = useState(null); // null = đóng, "moi" = thêm, đối tượng = sửa tài khoản đó

  const taiLai = useCallback(async () => {
    try {
      setDu(
        await layDanhSachTaiKhoan({
          tu_khoa: tuKhoa || undefined,
          ma_vai_tro: locVaiTro || undefined,
          bo_qua: trang * MOI_TRANG,
          gioi_han: MOI_TRANG,
        })
      );
      setLoi("");
    } catch (err) {
      setLoi(layThongTinLoi(err, "Không tải được danh sách tài khoản."));
    }
  }, [tuKhoa, locVaiTro, trang]);

  useEffect(() => {
    taiLai();
  }, [taiLai]);

  useEffect(() => {
    layVaiTro().then(setVaiTro).catch(() => {});
  }, []);

  function onTim(e) {
    e.preventDefault();
    setTrang(0);
    setTuKhoa(tuKhoaNhap.trim());
  }

  async function doiTinhTrang(tk) {
    const moi = tk.tinh_trang === TINH_TRANG.KHOA ? TINH_TRANG.HOAT_DONG : TINH_TRANG.KHOA;
    try {
      await suaTaiKhoan(tk.ma_nguoi_dung, { tinh_trang: moi });
      await taiLai();
    } catch (err) {
      setLoi(layThongTinLoi(err, "Không đổi được tình trạng."));
    }
  }

  async function xoa(tk) {
    if (!window.confirm(`Xóa tài khoản ${tk.ma_nguoi_dung}? Thao tác không thể hoàn tác.`)) return;
    try {
      await xoaTaiKhoan(tk.ma_nguoi_dung);
      await taiLai();
    } catch (err) {
      setLoi(layThongTinLoi(err, "Không xóa được tài khoản."));
    }
  }

  function onXong() {
    setDangMo(null);
    taiLai();
  }

  const soTrang = Math.max(1, Math.ceil(du.tong / MOI_TRANG));

  return (
    <section className="ad-panel ad-tai-khoan-panel">
      <AdminPanelHeader title="Quản lý tài khoản">
        <button
          type="button"
          className="ad-panel-action"
          onClick={() => setDangMo("moi")}
        >
          <i className="fa-solid fa-plus"></i> Thêm tài khoản
        </button>
      </AdminPanelHeader>

      <form className="ad-thanh-loc" onSubmit={onTim}>
        <input
          placeholder="Tìm theo mã đăng nhập..."
          value={tuKhoaNhap}
          onChange={(e) => setTuKhoaNhap(e.target.value)}
        />
        <select
          value={locVaiTro}
          onChange={(e) => {
            setLocVaiTro(e.target.value);
            setTrang(0);
          }}
        >
          <option value="">Tất cả vai trò</option>
          {vaiTro.map((v) => (
            <option key={v.ma_vai_tro} value={v.ma_vai_tro}>{v.ten_vai_tro}</option>
          ))}
        </select>
        <button>Tìm</button>
      </form>

      {loi && <div className="ad-loi">{loi}</div>}

      <div className="ad-cuon">
        <table className="ad-bang">
          <thead>
            <tr>
              <th>Mã đăng nhập</th>
              <th>Họ tên</th>
              <th>Vai trò</th>
              <th>Tình trạng</th>
              <th>Thao tác</th>
            </tr>
          </thead>
          <tbody>
            {du.muc.length === 0 && (
              <tr><td colSpan={5} className="ad-rong">Không có tài khoản nào.</td></tr>
            )}
            {du.muc.map((tk) => (
              <tr key={tk.ma_nguoi_dung}>
                <td>{tk.ma_nguoi_dung}</td>
                <td>{tk.ho_ten || "—"}</td>
                <td>
                  {tk.vai_tro.map((v) => (
                    <span key={v.ma_vai_tro} className="ad-tt ad-tt-dang">{v.ten_vai_tro}</span>
                  ))}
                </td>
                <td>
                  <span className={tk.tinh_trang === TINH_TRANG.KHOA ? "ad-tt ad-tt-loi" : "ad-tt ad-tt-ok"}>
                    {tk.tinh_trang}
                  </span>
                </td>
                <td className="ad-thao-tac">
                  <div className="ad-tai-khoan-actions">
                    <button
                      type="button"
                      className="ad-hanh-dong ad-sua"
                      onClick={() => setDangMo(tk)}
                      title={`Sửa tài khoản ${tk.ma_nguoi_dung}`}
                    >
                      <i className="fa-solid fa-pen-to-square" aria-hidden="true"></i>
                      <span>Sửa</span>
                    </button>
                    <button
                      type="button"
                      className={`ad-hanh-dong ${tk.tinh_trang === TINH_TRANG.KHOA ? "ad-mo-khoa" : "ad-khoa"}`}
                      onClick={() => doiTinhTrang(tk)}
                      title={`${tk.tinh_trang === TINH_TRANG.KHOA ? "Mở khóa" : "Khóa"} tài khoản ${tk.ma_nguoi_dung}`}
                    >
                      <i
                        className={`fa-solid ${tk.tinh_trang === TINH_TRANG.KHOA ? "fa-lock-open" : "fa-lock"}`}
                        aria-hidden="true"
                      ></i>
                      <span>{tk.tinh_trang === TINH_TRANG.KHOA ? "Mở khóa" : "Khóa"}</span>
                    </button>
                    <button
                      type="button"
                      className="ad-hanh-dong ad-xoa"
                      onClick={() => xoa(tk)}
                      title={`Xóa tài khoản ${tk.ma_nguoi_dung}`}
                    >
                      <i className="fa-solid fa-trash-can" aria-hidden="true"></i>
                      <span>Xóa</span>
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="ad-phan-trang">
        <button disabled={trang === 0} onClick={() => setTrang(trang - 1)}>← Trước</button>
        <span>Trang {trang + 1} / {soTrang} ({du.tong} tài khoản)</span>
        <button disabled={trang + 1 >= soTrang} onClick={() => setTrang(trang + 1)}>Sau →</button>
      </div>

      {dangMo && (
        <Modal tieuDe={dangMo === "moi" ? "Thêm tài khoản" : `Sửa ${dangMo.ma_nguoi_dung}`} onDong={() => setDangMo(null)}>
          <TaiKhoanForm
            taiKhoan={dangMo === "moi" ? null : dangMo}
            vaiTro={vaiTro}
            onXong={onXong}
            onDong={() => setDangMo(null)}
          />
        </Modal>
      )}
    </section>
  );
}