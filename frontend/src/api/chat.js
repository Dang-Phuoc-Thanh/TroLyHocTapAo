import client from "./client";

function chuanHoaPhien(p){
    return {
        ma:p.ma??p.ma_phien??p.ma_phien_hoi_thoai??p.MaPhienHoiThoai??p.id,
        ten:p.ten??p.chu_de??p.chu_de_hoi_thoai??p.ChuDeHoiThoai??""
    };

}

function chuanHoaTinNhan(t) {
  const loai = String(
    t.loai_tin_nhan ?? t.nguoi_gui ?? t.vai_tro ?? t.LoaiTinNhan ?? t.role ?? ""
  ).toLowerCase();
  const laSinhVien = ["sinhvien", "student", "user"].includes(loai);

  let nguon = t.nguon ?? t.Nguon ?? [];
  if (typeof nguon === "string") {
    try { nguon = JSON.parse(nguon); } catch { nguon = []; }
  }
  return {
    vaiTro: laSinhVien ? "SINHVIEN" : "TROLY",
    noiDung: t.noi_dung ?? t.NoiDung ?? t.content ?? "",
    nguon: Array.isArray(nguon) ? nguon : [],
    nhom: t.nhom ?? t.Nhom ?? null,
  };
}
export async function guiCauHoi(cauHoi,maPhien){
    const {data}=await client.post("/chat",{
        cau_hoi:cauHoi,
        ma_phien_hoi_thoai:maPhien,
    });
    return data;
}

export async function layDanhSachPhien(){
    const {data}=await client.get("/sessions");
    return Array.isArray(data)?data.map(chuanHoaPhien):[];
}

export async function layChiTietPhien(maPhien){
    if(maPhien===undefined||maPhien===null||maPhien===""){
        throw new Error("Mã phiên hội thoại không hợp lệ");
    }
    const {data}=await client.get(`/session/${maPhien}`);
    return Array.isArray(data)?data.map(chuanHoaTinNhan):[];
}
