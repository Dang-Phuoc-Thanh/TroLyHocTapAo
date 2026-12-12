import client from './client';

export async function login(username,password){
    const body=new URLSearchParams({username,password});
    const {data}=await client.post("/auth/login",body);
    return data;
}