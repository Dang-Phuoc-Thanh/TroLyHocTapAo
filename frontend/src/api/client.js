import axios from "axios";

const client= axios.create({baseURL:"http://127.0.0.1:8000/api/v1"});

client.interceptors.request.use((config)=>{
    const token=sessionStorage.getItem("token");
    if (token) config.headers.Authorization=`Bearer ${token}`;
    return config;
});

client.interceptors.response.use(
    (res)=>res,
    (err)=>{
        const laTrangLogin =err.config?.url?.includes("auth/login");
        if(err.response?.status===401 && !laTrangLogin){
            sessionStorage.removeItem("token");
            sessionStorage.removeItem("role");
            window.location.href="login";
        }
        return Promise.reject(err);
    }
);

export default client;

