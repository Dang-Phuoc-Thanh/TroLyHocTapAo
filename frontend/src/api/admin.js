import client from './client';

function chuanHoaTaiLieu(t){
    return {
        ma:t.ma_tai_lieu?? t.MaTaiLieu??t.id,
        ten:t.ten_file?? t.TenFile??"",
        danhMuc:t.danh_muc??t.DanhMuc??t.danhMuc??"",
        maCtdt:t.ma_chuong_trinh_dao_tao??t.MaChuongTrinhDaoTao??"",
        soChunk:t.so_chunk??t.SoChunk??0,
        trangThai:t.trang_thai??t.TrangThai??"",
        loi:t.ghi_chu_loi??t.GhiChuLoi??"",
        ngayTao:t.ngay_tao??t.NgayTao??"",

    };

}
export  async function layDanhSachTaiLieu(){
    const{data} =await client.get("/admin/tai-lieu");
    const ds=Array.isArray(data)?data:data.items??data.tai_lieu??[];
    return ds.map(chuanHoaTaiLieu);
}

export async function taiLenTaiLieu(file,danhMuc,maCtdt=""){
    const form =new FormData();
    form.append("file",file);
    form.append("danh_muc",danhMuc);
    if(maCtdt) form.append("ma_chuong_trinh_dao_tao",maCtdt);
    const {data}=await client.post("/admin/tai-lieu",form);
    return data;
}

// Xóa tài liệu: backend xóa trong ChromaDB, bảng TaiLieu và file trên ổ đĩa
export async function xoaTaiLieu(ma){
    const {data}=await client.delete(`/admin/tai-lieu/${ma}`);
    return data;
}

// Danh sách chương trình đào tạo (mã, tên, năm...) từ API riêng GET /chuong-trinh-dao-tao
export async function layDanhSachChuongTrinh(){
    const {data}=await client.get("/chuong-trinh-dao-tao");
    return Array.isArray(data) ? data : [];
}

export async function layThongKe(){
    const {data}=await client.get("admin/thong-ke");
    return data;
}

export async function layDanhSachDanhGia(){
    const {data}=await client.get("/admin/danh-sach-danh-gia");
    return {
        "Mã đánh giá":data.MaDanhGia,
        "Mã sinh viên": data.MaSinhVien,
        "Tên sinh viên": data.TenSinhVien,
        "Điểm tốc độ phản hồi":data.DiemTocDoPhanHoi,
        "Điểm trải ngiệm":data.DiemTraiNghiem,
        "Nội dung góp ý":data.NoiDungGopY,
        "Thời gian":data.ThoiGianDanhGia,
    }
}
// Chuẩn hóa khóa tiếng Việt của backend sang camelCase để trang dễ dùng
export async function layTongHopDanhGia(){
    const {data}=await client.get("/admin/tong-hop-danh-gia");
    return {
        soLuong: data["Số Lượng"] ?? 0,
        diemTraiNghiem: data["Điểm trải nghiệm:"] ?? null,
        diemTocDo: data["Điểm tốc độ phản hồi"] ?? null,
        danhSach: (data["Danh sách"] ?? []).map((d) => ({
            maDanhGia: d["Mã đánh giá"],
            maSinhVien: d["Mã sinh viên"],
            tenSinhVien: d["Tên sinh viên"],
            diemTocDo: Number(d["Điểm tốc độ phản hồi"]),
            diemTraiNghiem: Number(d["Điểm trải ngiệm"]),
            gopY: d["Nội dung góp ý"],
            ngay: d["Thời gian"],
        })),
    };
}

export async function layDanhSachTaiKhoan(params){
    const {data}=await client.get("/admin/danh-sach-tai-khoan", { params });
    return data;

}
export async function layVaiTro(){
    const {data}=await client.get("/admin/vai-tro");
    return data;
}

export async function layDuLieuFormTaiKhoan(){
    const {data}=await client.get("/admin/du-lieu-form-tai-khoan");
    return data;
}

export async function taoTaiKhoan(body){
    const {data}=await client.post("/admin/tao-tai-khoan",body);
    return data;
}

export async function suaTaiKhoan(ma,body){
    const {data}=await client.patch(`/admin/sua-tai-khoan/${ma}`,body);
    return data;
}

export async function xoaTaiKhoan(ma){
    const {data}=await client.delete(`/admin/xoa-tai-khoan/${ma}`);
    return data;
}