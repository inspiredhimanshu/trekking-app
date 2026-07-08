import axios from "axios";

const api = axios.create({
    baseURL: "http://localhost:5000"
})

api.interceptors.request.use(config => {
    const token = localStorage.getItem("token");
    if (token) {
        config.headers.Authorization = `Bearer ${token}`
    }
    return config
})

// Auto-logout only on 401 (token expired/invalid)
api.interceptors.response.use(
    response => response,
    error => {
        if (error.response?.status === 401) {
            // Only clear if we actually had a token (not on login page)
            if (localStorage.getItem("token")) {
                localStorage.removeItem("token");
                localStorage.removeItem("user_name");
                localStorage.removeItem("role");
                localStorage.removeItem("user_id");
                window.location.href = "/";
            }
        }
        return Promise.reject(error);
    }
)

export default api