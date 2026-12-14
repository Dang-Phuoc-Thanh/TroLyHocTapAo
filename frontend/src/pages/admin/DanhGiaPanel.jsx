import { useEffect, useState } from "react";
import {
    Bar, BarChart, CartesianGrid, Legend, Line, LineChart,
    ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import { layTongHopDanhGia } from "../../api/admin";
import AdminPanelHeader from "./AdminPanelHeader";
import "./ThongKePanel.css";
import "./DanhGiaPanel.css";

// Cùng màu với trang Thống kê để hai trang thống nhất
const MAU_TRAI_NGHIEM = "#257de0";
const MAU_TOC_DO = "#f47230";

const dinhDangSo = new Intl.NumberFormat("vi-VN", { maximumFractionDigits: 2 });

function ngayNgan(iso) {
    const [, thang, ngay] = String(iso).split("-");
    return `${ngay}/${thang}`;
}

// Đếm số lượt theo từng mức sao 1..5 cho cả hai tiêu chí
function tinhPhanBo(danhSach) {
    return [1, 2, 3, 4, 5].map((sao) => ({
        nhan: `${sao} ★`,
        traiNghiem: danhSach.filter((d) => Math.round(d.diemTraiNghiem) === sao).length,
        tocDo: danhSach.filter((d) => Math.round(d.diemTocDo) === sao).length,
    }));
}

// Điểm trung bình theo ngày (cũ -> mới)
function tinhTheoNgay(danhSach) {
    const nhom = {};
    for (const d of danhSach) {
        if (!d.ngay) continue;
        nhom[d.ngay] ??= { ngay: d.ngay, tongTN: 0, tongTD: 0, soLuot: 0 };
        nhom[d.ngay].tongTN += d.diemTraiNghiem;
        nhom[d.ngay].tongTD += d.diemTocDo;
        nhom[d.ngay].soLuot += 1;
    }
    return Object.values(nhom)
        .sort((a, b) => a.ngay.localeCompare(b.ngay))
        .map((n) => ({
            ngay: n.ngay,
            traiNghiem: Math.round((n.tongTN / n.soLuot) * 100) / 100,
            tocDo: Math.round((n.tongTD / n.soLuot) * 100) / 100,
            soLuot: n.soLuot,
        }));
}

function TheSoLieu({ icon, nhan, giaTri, phu, mau }) {
    return (
        <div className="ad-tk-the" style={{ "--tk-mau": mau }}>
            <span className="ad-tk-the-icon"><i className={`fa-solid ${icon}`}></i></span>
            <div>
                <p className="ad-tk-the-nhan">{nhan}</p>
                <b className="ad-tk-the-so">{giaTri}</b>
                {phu && <p className="ad-tk-the-phu">{phu}</p>}
            </div>
        </div>
    );
}

function KhungBieuDo({ tieuDe, moTa, children }) {
    return (
        <div className="ad-tk-khung">
            <div className="ad-tk-khung-dau">
                <h3>{tieuDe}</h3>
                {moTa && <p>{moTa}</p>}
            </div>
            {children}
        </div>
    );
}

function TooltipGon({ active, payload, label, dinhDangNhan }) {
    if (!active || !payload || payload.length === 0) return null;
    return (
        <div className="ad-tk-tooltip">
            {label !== undefined && (
                <p className="ad-tk-tooltip-nhan">{dinhDangNhan ? dinhDangNhan(label) : label}</p>
            )}
            {payload.map((p) => (
                <p key={p.dataKey}>
                    <span className="ad-tk-cham" style={{ background: p.color }}></span>
                    {p.name}: <b>{dinhDangSo.format(p.value)}</b>
                </p>
            ))}
        </div>
    );
}

// Hiện điểm dạng 5 ngôi sao + con số
function SaoDiem({ diem }) {
    const tron = Math.round(diem);
    return (
        <span className="ad-dg-sao" aria-label={`${diem} trên 5 sao`}>
            {[1, 2, 3, 4, 5].map((i) => (
                <i key={i} className={i <= tron ? "fa-solid fa-star" : "fa-regular fa-star"} aria-hidden="true"></i>
            ))}
            <b className={`ad-dg-diem ad-dg-diem-${tron <= 2 ? "thap" : tron === 3 ? "vua" : "cao"}`}>
                {dinhDangSo.format(diem)}
            </b>
        </span>
    );
}

export default function DanhGiaPanel() {
    const [loi, setLoi] = useState("");
    const [du, setDu] = useState(null);
    const [tieuChi, setTieuChi] = useState("tat_ca");
    const [mucDiem, setMucDiem] = useState("tat_ca"); 

    useEffect(() => {
        layTongHopDanhGia()
            .then(setDu)
            .catch(() => setLoi("Không tải được tổng hợp đánh giá."));
    }, []);

    if (loi || !du) {
        return (
            <section className="ad-panel ad-danh-gia">
                <AdminPanelHeader title="Đánh giá hệ thống" />
                {loi ? <div className="ad-loi">{loi}</div> : <p className="ad-rong">Đang tải...</p>}
            </section>
        );
    }

    const danhSach = du.danhSach;
    const coDuLieu = danhSach.length > 0;
    const phanBo = tinhPhanBo(danhSach);
    const theoNgay = tinhTheoNgay(danhSach);
    const soHaiLong = danhSach.filter((d) => d.diemTraiNghiem >= 4).length;
    const tyLeHaiLong = coDuLieu ? Math.round((soHaiLong / danhSach.length) * 100) : 0;

    // [LỌC - BƯỚC 2] Thay dòng dưới bằng phần lọc
    const danhSachHienThi = danhSach.filter((d) => {
        if (tieuChi === "tat_ca" || mucDiem === "tat_ca") return true;
        return Math.round(d[tieuChi]) === Number(mucDiem);
    });

    return (
        <section className="ad-panel ad-danh-gia">
            <AdminPanelHeader title="Đánh giá hệ thống" />
            <p className="ad-dg-mo-ta">Mức độ hài lòng của sinh viên với trợ lý học tập</p>

            {/* Thẻ số liệu */}
            <div className="ad-tk-hang-the">
                <TheSoLieu icon="fa-comment-dots" nhan="Lượt đánh giá" mau="#5146df"
                    giaTri={dinhDangSo.format(du.soLuong)}
                    phu={`${danhSach.filter((d) => d.gopY).length} lượt có góp ý`} />
                <TheSoLieu icon="fa-face-smile" nhan="Trải nghiệm TB" mau={MAU_TRAI_NGHIEM}
                    giaTri={du.diemTraiNghiem != null ? `${dinhDangSo.format(du.diemTraiNghiem)} / 5` : "—"}
                    phu="Mức độ hài lòng chung" />
                <TheSoLieu icon="fa-bolt" nhan="Tốc độ phản hồi TB" mau={MAU_TOC_DO}
                    giaTri={du.diemTocDo != null ? `${dinhDangSo.format(du.diemTocDo)} / 5` : "—"}
                    phu="Cảm nhận về thời gian trả lời" />
                <TheSoLieu icon="fa-thumbs-up" nhan="Tỷ lệ hài lòng" mau="#059669"
                    giaTri={coDuLieu ? `${tyLeHaiLong}%` : "—"}
                    phu={`${soHaiLong} lượt trải nghiệm từ 4★`} />
            </div>

            {/* Biểu đồ */}
            <div className="ad-tk-luoi ad-dg-luoi">
                <KhungBieuDo tieuDe="Phân bố điểm" moTa="Số lượt theo mức sao của từng tiêu chí">
                    {!coDuLieu ? <div className="ad-tk-rong">Chưa có đánh giá</div> : (
                        <ResponsiveContainer width="100%" height={250}>
                            <BarChart data={phanBo} margin={{ top: 10, right: 8, left: -20, bottom: 0 }} barGap={2}>
                                <CartesianGrid stroke="#eef0f5" vertical={false} />
                                <XAxis dataKey="nhan" tick={{ fontSize: 12, fill: "#68738a" }} axisLine={false} tickLine={false} />
                                <YAxis allowDecimals={false} tick={{ fontSize: 12, fill: "#68738a" }} axisLine={false} tickLine={false} />
                                <Tooltip content={<TooltipGon />} cursor={{ fill: "#f3f4fa" }} />
                                <Legend iconType="circle" iconSize={9} wrapperStyle={{ fontSize: 13, color: "#3c4660" }} />
                                <Bar dataKey="traiNghiem" name="Trải nghiệm" fill={MAU_TRAI_NGHIEM} radius={[4, 4, 0, 0]} maxBarSize={22} />
                                <Bar dataKey="tocDo" name="Tốc độ phản hồi" fill={MAU_TOC_DO} radius={[4, 4, 0, 0]} maxBarSize={22} />
                            </BarChart>
                        </ResponsiveContainer>
                    )}
                </KhungBieuDo>

                <KhungBieuDo tieuDe="Điểm trung bình theo ngày" moTa="Theo dõi chất lượng trợ lý qua thời gian">
                    {theoNgay.length === 0 ? <div className="ad-tk-rong">Chưa có đánh giá</div> : (
                        <ResponsiveContainer width="100%" height={250}>
                            <LineChart data={theoNgay} margin={{ top: 10, right: 12, left: -20, bottom: 0 }}>
                                <CartesianGrid stroke="#eef0f5" vertical={false} />
                                <XAxis dataKey="ngay" tickFormatter={ngayNgan} tick={{ fontSize: 12, fill: "#68738a" }}
                                    axisLine={false} tickLine={false} minTickGap={16} />
                                <YAxis domain={[1, 5]} ticks={[1, 2, 3, 4, 5]} tick={{ fontSize: 12, fill: "#68738a" }}
                                    axisLine={false} tickLine={false} />
                                <Tooltip content={<TooltipGon dinhDangNhan={ngayNgan} />}
                                    cursor={{ stroke: "#c7cbe0", strokeDasharray: "4 4" }} />
                                <Legend iconType="circle" iconSize={9} wrapperStyle={{ fontSize: 13, color: "#3c4660" }} />
                                <Line type="monotone" dataKey="traiNghiem" name="Trải nghiệm" stroke={MAU_TRAI_NGHIEM}
                                    strokeWidth={2} dot={{ r: 4, strokeWidth: 2, fill: "#fff" }} activeDot={{ r: 5 }} />
                                <Line type="monotone" dataKey="tocDo" name="Tốc độ phản hồi" stroke={MAU_TOC_DO}
                                    strokeWidth={2} dot={{ r: 4, strokeWidth: 2, fill: "#fff" }} activeDot={{ r: 5 }} />
                            </LineChart>
                        </ResponsiveContainer>
                    )}
                </KhungBieuDo>
            </div>

            {/* Danh sách */}
            <div className="ad-dg-dau-ds">
                <h3>Danh sách đánh giá</h3>
                <span className="ad-dg-dem">Hiển thị {danhSachHienThi.length} / {danhSach.length}</span>
            </div>

                        <div className="ad-dg-loc">
                <label htmlFor="dg-tieu-chi">Lọc theo</label>
                <select
                    id="dg-tieu-chi"
                    value={tieuChi}
                    onChange={(e) => {
                        setTieuChi(e.target.value);
                        if (e.target.value === "tat_ca") setMucDiem("tat_ca");
                    }}
                >
                    <option value="tat_ca">Tất cả tiêu chí</option>
                    <option value="diemTraiNghiem">Điểm trải nghiệm</option>
                    <option value="diemTocDo">Điểm tốc độ phản hồi</option>
                </select>

                <select
                    value={mucDiem}
                    onChange={(e) => setMucDiem(e.target.value)}
                    disabled={tieuChi === "tat_ca"}
                    aria-label="Mức điểm"
                >
                    <option value="tat_ca">Tất cả mức điểm</option>
                    {[5, 4, 3, 2, 1].map((sao) => (
                        <option key={sao} value={sao}>{sao} sao</option>
                    ))}
                </select>

                <button
                    type="button"
                    className="ad-dg-xoa-loc"
                    onClick={() => { setTieuChi("tat_ca"); setMucDiem("tat_ca"); }}
                    disabled={tieuChi === "tat_ca"}
                >
                    <i className="fa-solid fa-xmark"></i> Bỏ lọc
                </button>
            </div>

            {danhSachHienThi.length === 0 ? (
                <p className="ad-rong">
                    {danhSach.length === 0 ? "Chưa có đánh giá nào." : "Không có đánh giá nào khớp bộ lọc."}
                </p>
            ) : (
                <div className="ad-cuon">
                    <table className="ad-bang ad-dg-bang">
                        <thead>
                            <tr>
                                <th>Sinh viên</th>
                                <th>Trải nghiệm</th>
                                <th>Tốc độ phản hồi</th>
                                <th>Góp ý</th>
                                <th>Ngày</th>
                            </tr>
                        </thead>
                        <tbody>
                            {danhSachHienThi.map((d) => (
                                <tr key={d.maDanhGia}>
                                    <td>
                                        <span className="ad-dg-ten">{d.tenSinhVien ?? "—"}</span>
                                        <span className="ad-dg-ma">{d.maSinhVien}</span>
                                    </td>
                                    <td><SaoDiem diem={d.diemTraiNghiem} /></td>
                                    <td><SaoDiem diem={d.diemTocDo} /></td>
                                    <td className="ad-dg-gop-y">
                                        {d.gopY ? d.gopY : <span className="ad-dg-khong">Không có góp ý</span>}
                                    </td>
                                    <td className="ad-dg-ngay">{d.ngay ? ngayNgan(d.ngay) + "/" + d.ngay.slice(0, 4) : "—"}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}
        </section>
    );
}

