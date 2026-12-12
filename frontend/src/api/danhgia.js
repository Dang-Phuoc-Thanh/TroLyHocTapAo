import client from './client';

export async function guiDanhGia({diemTocDoPhanHoi,diemTraiNghiem,noiDungGopY}){
    const {data} = await client.post("/danh-gia",{
        DiemTocDoPhanHoi:diemTocDoPhanHoi,
        DiemTraiNghiem:diemTraiNghiem,
        NoiDungGopY:noiDungGopY|| null,
        
    })
    return data;
}