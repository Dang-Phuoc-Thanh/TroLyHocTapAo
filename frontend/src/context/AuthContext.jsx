import { createContext, useContext,useState} from "react" 
import {login as apiLogin} from "../api/auth";

const AuthContext =createContext();

export function AuthProvider({children}){
    const [token,setToken]= useState(sessionStorage.getItem("token"));
    const [role,setRole] = useState(sessionStorage.getItem("role"));

    async function dangNhap(username,password){
        const data=await apiLogin(username,password)
        sessionStorage.setItem("token",data.access_token);
        sessionStorage.setItem("role",data.role);
        localStorage.setItem("name",data.ho_ten || username);
        setToken(data.access_token);
        setRole(data.role);
        return data.role;
    }

    function dangXuat(){
        sessionStorage.removeItem("token");
        sessionStorage.removeItem("role");
        localStorage.removeItem("name");
        setToken(null);
        setRole(null);

    }

    return (
        <AuthContext.Provider value={{token,role,dangNhap,dangXuat}}>
            {children}
        </AuthContext.Provider>
    );
}

export const useAuth =() =>useContext(AuthContext);
