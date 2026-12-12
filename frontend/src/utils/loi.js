export function layThongTinLoi(err,macDinh){
    const loi=err.response?.data?.detail;
    if( typeof loi==="string" )return loi;
    if (Array.isArray(loi) && loi[0]?.msg) return loi[0].msg; // lỗi 422 của Pydantic
  return macDinh;
}