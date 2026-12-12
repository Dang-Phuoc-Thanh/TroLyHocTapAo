import client from './client';

export async function layHoSo(){
    const {data}=await client.get("/ho-so");
    return data;
} 

export async function capNhatHoSo(duLieu){
    const {data}=await client.patch("/cap-nhat-ho-so",duLieu);
    return data;
}

export async function doiMatKhau(matKhauCu,matKhauMoi){
    const {data} =await client.post("/doi-mat-khau",{mat_khau_cu:matKhauCu,mat_khau_moi:matKhauMoi});
    
}