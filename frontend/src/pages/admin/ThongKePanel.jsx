import { useEffect, useState } from "react";
import {
    Area, AreaChart, Bar, BarChart, CartesianGrid, Cell, Legend, Pie, PieChart,
    ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import { layThongKe } from "../../api/admin";
import AdminPanelHeader from "./AdminPanelHeader";
import "./ThongKePanel.css";

// Màu theo vai trò (đã kiểm tra phân biệt được với người mù màu)
const MAU_CHINH = "#5146df";
const MAU_NHOM = {
    RAG_LLM: "#257de0",
    CSDL: "#f47230",
    CSDL_RAG_LLM: "#00b894",
    "Không rõ": "#a0a8b8",
};
const TEN_NHOM = {
    RAG_LLM: "Tra cứu tài liệu",
    CSDL: "Dữ liệu cá nhân",
    CSDL_RAG_LLM: "Kết hợp",
    "Không rõ": "Không rõ",
};
const MAU_TRAI_NGHIEM = "#257de0";
const MAU_TOC_DO = "#f47230";

const dinhDangSo = new Intl.NumberFormat("vi-VN");

function ngayNgan(iso) {
    const [, thang, ngay] = iso.split("-");
    return `${ngay}/${thang}`;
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

function KhungBieuDo({ tieuDe, moTa, children, rong }) {
    return (
        <div className={rong ? "ad-tk-khung ad-tk-khung-rong" : "ad-tk-khung"}>
            <div className="ad-tk-khung-dau">
                <h3>{tieuDe}</h3>
                {moTa && <p>{moTa}</p>}
            </div>
            {children}
        </div>
    );
}

function KhongCoDuLieu() {
    return <div className="ad-tk-rong">Chưa có dữ liệu</div>;
}

function TooltipGon({ active, payload, label, dinhDangNhan }) {
    if (!active || !payload || payload.length === 0) return null;
    return (
        <div className="ad-tk-tooltip">
            {label !== undefined && <p className="ad-tk-tooltip-nhan">{dinhDangNhan ? dinhDangNhan(label) : label}</p>}
            {payload.map((p) => (
                <p key={p.dataKey ?? p.name}>
                    <span className="ad-tk-cham" style={{ background: p.color ?? p.payload?.mau }}></span>
                    {p.name}: <b>{dinhDangSo.format(p.value)}</b>
                </p>
            ))}
        </div>
    );
}

export default function ThongKePanel() {
    const [du, setDu] = useState(null);
    const [loi, setLoi] = useState("");

    useEffect(() => {
        layThongKe().then(setDu).catch(() => setLoi("Không tải được thống kê."));
    }, []);

    if (loi || !du) {
        return (
            <section className="ad-panel ad-thong-ke">
                <AdminPanelHeader title="Thống kê hệ thống" />
                {loi ? <div className="ad-loi">{loi}</div> : <p className="ad-rong">Đang tải ...</p>}
            </section>
        );
    }

    const theoNgay = du.cau_hoi_theo_ngay ?? [];
    const tongTrongKy = theoNgay.reduce((s, d) => s + d.so_luong, 0);

    const nhom = (du.nhom_xu_ly ?? [])
        .map((n) => ({ ...n, ten: TEN_NHOM[n.nhom] ?? n.nhom, mau: MAU_NHOM[n.nhom] ?? "#a0a8b8" }))
        .sort((a, b) => b.so_luong - a.so_luong);
    const tongNhom = nhom.reduce((s, n) => s + n.so_luong, 0);

    const chuDe = [...(du.chu_de_cau_hoi ?? [])].sort((a, b) => b.so_luong - a.so_luong);
    const danhGia = du.danh_gia ?? {};
    const phanBo = (danhGia.phan_bo ?? []).map((p) => ({ ...p, nhan: `${p.sao} ★` }));
    const coDanhGia = (danhGia.so_luot ?? 0) > 0;

    return (
        <section className="ad-panel ad-thong-ke">
            <AdminPanelHeader title="Thống kê hệ thống" />
            <p className="ad-thong-ke-mo-ta">Tổng quan hoạt động và dữ liệu đào tạo</p>

            {/* Hàng thẻ số liệu */}
            <div className="ad-tk-hang-the">
                <TheSoLieu icon="fa-user-graduate" nhan="Sinh viên" mau="#5146df"
                    giaTri={dinhDangSo.format(du.sinh_vien.tong)}
                    phu={`${du.sinh_vien.dang_hoc} đang học · ${du.sinh_vien.bao_luu} bảo lưu`} />
                <TheSoLieu icon="fa-file-lines" nhan="Tài liệu" mau="#0891b2"
                    giaTri={dinhDangSo.format(du.tai_lieu.tong)}
                    phu={`${du.tai_lieu.san_sang} sẵn sàng · ${du.tai_lieu.loi} lỗi`} />
                <TheSoLieu icon="fa-comments" nhan="Lượt hỏi" mau="#059669"
                    giaTri={dinhDangSo.format(du.tong_cau_hoi)}
                    phu={`${tongTrongKy} lượt trong ${theoNgay.length} ngày qua`} />
                <TheSoLieu icon="fa-star" nhan="Điểm trải nghiệm TB" mau="#d97706"
                    giaTri={danhGia.diem_trai_nghiem != null ? `${danhGia.diem_trai_nghiem} / 5` : "—"}
                    phu={`${danhGia.so_luot ?? 0} lượt đánh giá`} />
            </div>

            <div className="ad-tk-luoi">
                {/* Đường: lượt hỏi theo ngày */}
                <KhungBieuDo rong tieuDe="Lượt hỏi theo ngày" moTa={`${theoNgay.length} ngày gần nhất`}>
                    {tongTrongKy === 0 ? <KhongCoDuLieu /> : (
                        <ResponsiveContainer width="100%" height={260}>
                            <AreaChart data={theoNgay} margin={{ top: 10, right: 12, left: -16, bottom: 0 }}>
                                <defs>
                                    <linearGradient id="tkNen" x1="0" y1="0" x2="0" y2="1">
                                        <stop offset="0%" stopColor={MAU_CHINH} stopOpacity={0.22} />
                                        <stop offset="100%" stopColor={MAU_CHINH} stopOpacity={0} />
                                    </linearGradient>
                                </defs>
                                <CartesianGrid stroke="#eef0f5" vertical={false} />
                                <XAxis dataKey="ngay" tickFormatter={ngayNgan} tick={{ fontSize: 12, fill: "#68738a" }}
                                    axisLine={false} tickLine={false} minTickGap={16} />
                                <YAxis allowDecimals={false} tick={{ fontSize: 12, fill: "#68738a" }}
                                    axisLine={false} tickLine={false} />
                                <Tooltip content={<TooltipGon dinhDangNhan={ngayNgan} />}
                                    cursor={{ stroke: "#c7cbe0", strokeDasharray: "4 4" }} />
                                <Area type="monotone" dataKey="so_luong" name="Lượt hỏi" stroke={MAU_CHINH}
                                    strokeWidth={2} fill="url(#tkNen)"
                                    activeDot={{ r: 5, stroke: "#fff", strokeWidth: 2 }} />
                            </AreaChart>
                        </ResponsiveContainer>
                    )}
                </KhungBieuDo>

                {/* Tròn: nhóm xử lý */}
                <KhungBieuDo tieuDe="Cách trợ lý xử lý câu hỏi" moTa="Phân loại bởi bộ định tuyến">
                    {tongNhom === 0 ? <KhongCoDuLieu /> : (
                        <div className="ad-tk-tron">
                            <div className="ad-tk-tron-hinh">
                                <ResponsiveContainer width="100%" height={200}>
                                    <PieChart>
                                        <Pie data={nhom} dataKey="so_luong" nameKey="ten" innerRadius="62%"
                                            outerRadius="92%" paddingAngle={2} stroke="#fff" strokeWidth={2}>
                                            {nhom.map((n) => <Cell key={n.nhom} fill={n.mau} />)}
                                        </Pie>
                                        <Tooltip content={<TooltipGon />} />
                                    </PieChart>
                                </ResponsiveContainer>
                                <div className="ad-tk-tron-giua">
                                    <b>{dinhDangSo.format(tongNhom)}</b>
                                    <span>câu hỏi</span>
                                </div>
                            </div>
                            <ul className="ad-tk-chu-giai">
                                {nhom.map((n) => (
                                    <li key={n.nhom}>
                                        <span className="ad-tk-cham" style={{ background: n.mau }}></span>
                                        <span className="ad-tk-chu-giai-ten">{n.ten}</span>
                                        <b>{Math.round((n.so_luong / tongNhom) * 100)}%</b>
                                    </li>
                                ))}
                            </ul>
                        </div>
                    )}
                </KhungBieuDo>

                {/* Cột ngang: chủ đề */}
                <KhungBieuDo tieuDe="Chủ đề được hỏi nhiều" moTa="Số phiên hội thoại theo chủ đề">
                    {chuDe.length === 0 ? <KhongCoDuLieu /> : (
                        <ResponsiveContainer width="100%" height={Math.max(200, chuDe.length * 38)}>
                            <BarChart data={chuDe} layout="vertical" margin={{ top: 0, right: 28, left: 0, bottom: 0 }}>
                                <XAxis type="number" hide allowDecimals={false} />
                                <YAxis type="category" dataKey="chu_de" width={150} tick={{ fontSize: 12.5, fill: "#3c4660" }}
                                    axisLine={false} tickLine={false} />
                                <Tooltip content={<TooltipGon />} cursor={{ fill: "#f3f4fa" }} />
                                <Bar dataKey="so_luong" name="Số phiên" fill={MAU_CHINH} radius={[0, 4, 4, 0]}
                                    barSize={16} label={{ position: "right", fontSize: 12, fill: "#3c4660" }} />
                            </BarChart>
                        </ResponsiveContainer>
                    )}
                </KhungBieuDo>

                {/* Cột: phân bố đánh giá */}
                <KhungBieuDo tieuDe="Phân bố đánh giá" moTa={coDanhGia
                    ? `Tốc độ phản hồi TB: ${danhGia.diem_toc_do ?? "—"} / 5`
                    : "Số lượt theo mức sao"}>
                    {!coDanhGia ? <KhongCoDuLieu /> : (
                        <ResponsiveContainer width="100%" height={240}>
                            <BarChart data={phanBo} margin={{ top: 10, right: 8, left: -20, bottom: 0 }} barGap={2}>
                                <CartesianGrid stroke="#eef0f5" vertical={false} />
                                <XAxis dataKey="nhan" tick={{ fontSize: 12, fill: "#68738a" }} axisLine={false} tickLine={false} />
                                <YAxis allowDecimals={false} tick={{ fontSize: 12, fill: "#68738a" }} axisLine={false} tickLine={false} />
                                <Tooltip content={<TooltipGon />} cursor={{ fill: "#f3f4fa" }} />
                                <Legend iconType="circle" iconSize={9} wrapperStyle={{ fontSize: 13, color: "#3c4660" }} />
                                <Bar dataKey="trai_nghiem" name="Trải nghiệm" fill={MAU_TRAI_NGHIEM} radius={[4, 4, 0, 0]} maxBarSize={22} />
                                <Bar dataKey="toc_do" name="Tốc độ phản hồi" fill={MAU_TOC_DO} radius={[4, 4, 0, 0]} maxBarSize={22} />
                            </BarChart>
                        </ResponsiveContainer>
                    )}
                </KhungBieuDo>
            </div>
        </section>
    );
}
