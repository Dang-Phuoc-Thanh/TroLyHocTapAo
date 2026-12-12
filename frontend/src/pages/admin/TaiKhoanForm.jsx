import { useEffect, useState } from "react";
import {
  layDuLieuFormTaiKhoan,
  suaTaiKhoan,
  taoTaiKhoan,
} from "../../api/admin";
import { TINH_TRANG, VAI_TRO } from "../../constants";
import { layThongTinLoi } from "../../utils/loi";

const HO_SO_SINH_VIEN_MAC_DINH = {
  ten_sinh_vien: "",
  ngay_sinh: "",
  gioi_tinh: "",
  dia_chi_lien_he: "",
  email: "",
  so_dien_thoai: "",
  khoa_hoc: "",
  trang_thai_hoc_tap: "Đang học",
  ma_lop_sinh_hoat: "",
  ma_chuong_trinh_dao_tao: "",
};

const HO_SO_GIANG_VIEN_MAC_DINH = {
  ten_giang_vien: "",
  ma_hoc_vi: "",
  ngay_sinh: "",
  gioi_tinh: "",
  so_dien_thoai: "",
  email: "",
  dia_chi_lien_he: "",
  ma_nganh: "",
};

export default function TaiKhoanForm({ taiKhoan, vaiTro, onXong, onDong }) {
  const dangSua = Boolean(taiKhoan);
  const [ma, setMa] = useState(taiKhoan?.ma_nguoi_dung ?? "");
  const [matKhau, setMatKhau] = useState("");
  const [chon, setChon] = useState(taiKhoan?.vai_tro.map((v) => v.ma_vai_tro) ?? []);
  const [tinhTrang, setTinhTrang] = useState(taiKhoan?.tinh_trang ?? TINH_TRANG.HOAT_DONG);
  const [hoSoSinhVien, setHoSoSinhVien] = useState(HO_SO_SINH_VIEN_MAC_DINH);
  const [hoSoGiangVien, setHoSoGiangVien] = useState(HO_SO_GIANG_VIEN_MAC_DINH);
  const [duLieuForm, setDuLieuForm] = useState({
    lop_sinh_hoat: [],
    chuong_trinh_dao_tao: [],
    hoc_vi: [],
    nganh: [],
  });
  const [dangTaiDuLieu, setDangTaiDuLieu] = useState(false);
  const [dangGui, setDangGui] = useState(false);
  const [loi, setLoi] = useState("");

  const vaiTroSinhVien = vaiTro.find((v) => v.ten_vai_tro === VAI_TRO.SINH_VIEN);
  const vaiTroGiangVien = vaiTro.find((v) => v.ten_vai_tro === VAI_TRO.GIANG_VIEN);
  const taoHoSoSinhVien =
    !dangSua && vaiTroSinhVien && chon.includes(vaiTroSinhVien.ma_vai_tro);
  const taoHoSoGiangVien =
    !dangSua && vaiTroGiangVien && chon.includes(vaiTroGiangVien.ma_vai_tro);
  const danhMucThieu = [];
  if (taoHoSoSinhVien && !duLieuForm.lop_sinh_hoat.length) {
    danhMucThieu.push("lớp sinh hoạt");
  }
  if (taoHoSoSinhVien && !duLieuForm.chuong_trinh_dao_tao.length) {
    danhMucThieu.push("chương trình đào tạo");
  }
  if (taoHoSoGiangVien && !duLieuForm.hoc_vi.length) {
    danhMucThieu.push("học vị");
  }
  if (taoHoSoGiangVien && !duLieuForm.nganh.length) {
    danhMucThieu.push("ngành");
  }

  useEffect(() => {
    if (!taoHoSoSinhVien && !taoHoSoGiangVien) return undefined;
    let conHieuLuc = true;
    layDuLieuFormTaiKhoan()
      .then((data) => {
        if (conHieuLuc) setDuLieuForm(data);
      })
      .catch((err) => {
        if (conHieuLuc) {
          setLoi(layThongTinLoi(err, "Không tải được dữ liệu lớp, chương trình, học vị và ngành."));
        }
      })
      .finally(() => {
        if (conHieuLuc) setDangTaiDuLieu(false);
      });
    return () => {
      conHieuLuc = false;
    };
  }, [taoHoSoSinhVien, taoHoSoGiangVien]);

  function batTat(maVaiTro) {
    const maVaiTroHoSo = [
      vaiTroSinhVien?.ma_vai_tro,
      vaiTroGiangVien?.ma_vai_tro,
    ].filter(Boolean);
    const laVaiTroHoSo = maVaiTroHoSo.includes(maVaiTro);
    if (laVaiTroHoSo && !chon.includes(maVaiTro)) {
      setDangTaiDuLieu(true);
      setLoi("");
    } else if (laVaiTroHoSo && !maVaiTroHoSo.some((ma) => ma !== maVaiTro && chon.includes(ma))) {
      setDangTaiDuLieu(false);
    }
    setChon((cu) =>
      cu.includes(maVaiTro) ? cu.filter((x) => x !== maVaiTro) : [...cu, maVaiTro]
    );
  }

  function capNhatHoSoSinhVien(truong, giaTri) {
    setHoSoSinhVien((cu) => ({ ...cu, [truong]: giaTri }));
  }

  function capNhatHoSoGiangVien(truong, giaTri) {
    setHoSoGiangVien((cu) => ({ ...cu, [truong]: giaTri }));
  }

  async function onGui(e) {
    e.preventDefault();
    if (chon.length === 0) return setLoi("Chọn ít nhất một vai trò.");
    setDangGui(true);
    setLoi("");
    try {
      if (dangSua) {
        const gui = { ma_vai_tro: chon, tinh_trang: tinhTrang };
        if (matKhau) gui.mat_khau_moi = matKhau;
        await suaTaiKhoan(taiKhoan.ma_nguoi_dung, gui);
      } else {
        const gui = {
          ma_nguoi_dung: ma.trim(),
          mat_khau: matKhau,
          ma_vai_tro: chon,
        };
        if (taoHoSoSinhVien) {
          gui.sinh_vien = {
            ...hoSoSinhVien,
            ngay_sinh: hoSoSinhVien.ngay_sinh || null,
            dia_chi_lien_he: hoSoSinhVien.dia_chi_lien_he || null,
          };
        }
        if (taoHoSoGiangVien) {
          gui.giang_vien = {
            ...hoSoGiangVien,
            dia_chi_lien_he: hoSoGiangVien.dia_chi_lien_he || null,
          };
        }
        await taoTaiKhoan(gui);
      }
      onXong();
    } catch (err) {
      setLoi(layThongTinLoi(err, "Lưu không thành công."));
    } finally {
      setDangGui(false);
    }
  }

  return (
    <form className="ad-form" onSubmit={onGui}>
      <label>
        Mã đăng nhập
        <input
          value={ma}
          onChange={(e) => setMa(e.target.value)}
          disabled={dangSua}
          maxLength={14}
          required={!dangSua}
        />
      </label>

      <label>
        {dangSua ? "Mật khẩu mới (bỏ trống nếu không đổi)" : "Mật khẩu (tối thiểu 8 ký tự)"}
        <input
          type="password"
          value={matKhau}
          onChange={(e) => setMatKhau(e.target.value)}
          autoComplete="new-password"
          minLength={dangSua ? undefined : 8}
          required={!dangSua}
        />
      </label>

      <fieldset>
        <legend>Vai trò</legend>
        {vaiTro.map((v) => (
          <label key={v.ma_vai_tro} className="ad-tick">
            <input
              type="checkbox"
              checked={chon.includes(v.ma_vai_tro)}
              onChange={() => batTat(v.ma_vai_tro)}
            />
            {v.ten_vai_tro}
          </label>
        ))}
      </fieldset>

      {taoHoSoSinhVien && (
        <section className="ad-form-profile">
          <h4>Thông tin sinh viên</h4>
          <label>
            Họ và tên
            <input
              value={hoSoSinhVien.ten_sinh_vien}
              onChange={(e) => capNhatHoSoSinhVien("ten_sinh_vien", e.target.value)}
              maxLength={255}
              required
            />
          </label>
          <label>
            Ngày sinh
            <input
              type="date"
              value={hoSoSinhVien.ngay_sinh}
              onChange={(e) => capNhatHoSoSinhVien("ngay_sinh", e.target.value)}
            />
          </label>
          <label>
            Giới tính
            <select
              value={hoSoSinhVien.gioi_tinh}
              onChange={(e) => capNhatHoSoSinhVien("gioi_tinh", e.target.value)}
              required
            >
              <option value="">Chọn giới tính</option>
              <option value="Nam">Nam</option>
              <option value="Nữ">Nữ</option>
              <option value="Khác">Khác</option>
            </select>
          </label>
          <label>
            Email
            <input
              type="email"
              value={hoSoSinhVien.email}
              onChange={(e) => capNhatHoSoSinhVien("email", e.target.value)}
              maxLength={255}
              required
            />
          </label>
          <label>
            Số điện thoại (10 số)
            <input
              type="tel"
              value={hoSoSinhVien.so_dien_thoai}
              onChange={(e) => capNhatHoSoSinhVien("so_dien_thoai", e.target.value)}
              inputMode="numeric"
              pattern="[0-9]{10}"
              maxLength={10}
              required
            />
          </label>
          <label>
            Khóa học
            <input
              value={hoSoSinhVien.khoa_hoc}
              onChange={(e) => capNhatHoSoSinhVien("khoa_hoc", e.target.value)}
              maxLength={255}
              required
            />
          </label>
          <label>
            Tình trạng học tập
            <select
              value={hoSoSinhVien.trang_thai_hoc_tap}
              onChange={(e) => capNhatHoSoSinhVien("trang_thai_hoc_tap", e.target.value)}
              required
            >
              <option>Đang học</option>
              <option>Bảo lưu</option>
              <option>Đã tốt nghiệp</option>
              <option>Thôi học</option>
              <option>Nghỉ học</option>
            </select>
          </label>
          <label>
            Lớp sinh hoạt
            <select
              value={hoSoSinhVien.ma_lop_sinh_hoat}
              onChange={(e) => capNhatHoSoSinhVien("ma_lop_sinh_hoat", e.target.value)}
              required
            >
              <option value="">Chọn lớp sinh hoạt</option>
              {duLieuForm.lop_sinh_hoat.map((lop) => (
                <option key={lop.ma_lop_sinh_hoat} value={lop.ma_lop_sinh_hoat}>
                  {lop.ten_lop_sinh_hoat} ({lop.ma_lop_sinh_hoat})
                </option>
              ))}
            </select>
          </label>
          <label>
            Chương trình đào tạo
            <select
              value={hoSoSinhVien.ma_chuong_trinh_dao_tao}
              onChange={(e) =>
                capNhatHoSoSinhVien("ma_chuong_trinh_dao_tao", e.target.value)
              }
              required
            >
              <option value="">Chọn chương trình đào tạo</option>
              {duLieuForm.chuong_trinh_dao_tao.map((chuongTrinh) => (
                <option
                  key={chuongTrinh.ma_chuong_trinh_dao_tao}
                  value={chuongTrinh.ma_chuong_trinh_dao_tao}
                >
                  {chuongTrinh.ten_chuong_trinh_dao_tao} ({chuongTrinh.ma_chuong_trinh_dao_tao})
                </option>
              ))}
            </select>
          </label>
          <label>
            Địa chỉ liên hệ
            <input
              value={hoSoSinhVien.dia_chi_lien_he}
              onChange={(e) => capNhatHoSoSinhVien("dia_chi_lien_he", e.target.value)}
              maxLength={255}
            />
          </label>
        </section>
      )}

      {taoHoSoGiangVien && (
        <section className="ad-form-profile">
          <h4>Thông tin giảng viên</h4>
          <label>
            Họ và tên
            <input
              value={hoSoGiangVien.ten_giang_vien}
              onChange={(e) => capNhatHoSoGiangVien("ten_giang_vien", e.target.value)}
              maxLength={255}
              required
            />
          </label>
          <label>
            Học vị
            <select
              value={hoSoGiangVien.ma_hoc_vi}
              onChange={(e) => capNhatHoSoGiangVien("ma_hoc_vi", e.target.value)}
              required
            >
              <option value="">Chọn học vị</option>
              {duLieuForm.hoc_vi.map((hocVi) => (
                <option key={hocVi.ma_hoc_vi} value={hocVi.ma_hoc_vi}>
                  {hocVi.ten_hoc_vi} ({hocVi.ma_hoc_vi})
                </option>
              ))}
            </select>
          </label>
          <label>
            Ngày sinh
            <input
              type="date"
              value={hoSoGiangVien.ngay_sinh}
              onChange={(e) => capNhatHoSoGiangVien("ngay_sinh", e.target.value)}
              required
            />
          </label>
          <label>
            Giới tính
            <select
              value={hoSoGiangVien.gioi_tinh}
              onChange={(e) => capNhatHoSoGiangVien("gioi_tinh", e.target.value)}
              required
            >
              <option value="">Chọn giới tính</option>
              <option value="Nam">Nam</option>
              <option value="Nữ">Nữ</option>
              <option value="Khác">Khác</option>
            </select>
          </label>
          <label>
            Số điện thoại (10 số)
            <input
              type="tel"
              value={hoSoGiangVien.so_dien_thoai}
              onChange={(e) => capNhatHoSoGiangVien("so_dien_thoai", e.target.value)}
              inputMode="numeric"
              pattern="[0-9]{10}"
              maxLength={10}
              required
            />
          </label>
          <label>
            Email
            <input
              type="email"
              value={hoSoGiangVien.email}
              onChange={(e) => capNhatHoSoGiangVien("email", e.target.value)}
              maxLength={255}
              required
            />
          </label>
          <label>
            Ngành
            <select
              value={hoSoGiangVien.ma_nganh}
              onChange={(e) => capNhatHoSoGiangVien("ma_nganh", e.target.value)}
              required
            >
              <option value="">Chọn ngành</option>
              {duLieuForm.nganh.map((nganh) => (
                <option key={nganh.ma_nganh} value={nganh.ma_nganh}>
                  {nganh.ten_nganh} ({nganh.ma_nganh})
                </option>
              ))}
            </select>
          </label>
          <label>
            Địa chỉ liên hệ
            <input
              value={hoSoGiangVien.dia_chi_lien_he}
              onChange={(e) => capNhatHoSoGiangVien("dia_chi_lien_he", e.target.value)}
              maxLength={255}
            />
          </label>
        </section>
      )}

      {dangTaiDuLieu && <p className="ad-form-hint">Đang tải danh mục hồ sơ...</p>}
      {!dangTaiDuLieu && danhMucThieu.length > 0 && (
        <p className="ad-loi">
          Chưa có dữ liệu {danhMucThieu.join(", ")}. Hãy bổ sung danh mục trước khi tạo tài khoản.
        </p>
      )}

      {dangSua && (
        <label>
          Tình trạng
          <select value={tinhTrang} onChange={(e) => setTinhTrang(e.target.value)}>
            <option>{TINH_TRANG.HOAT_DONG}</option>
            <option>{TINH_TRANG.KHOA}</option>
          </select>
        </label>
      )}

      {loi && <div className="ad-loi">{loi}</div>}
      <div className="ad-nut-hang">
        <button type="button" className="ad-huy" onClick={onDong}>Hủy</button>
        <button disabled={dangGui || dangTaiDuLieu}>
          {dangGui ? "Đang lưu..." : "Lưu"}
        </button>
      </div>
    </form>
  );
}
