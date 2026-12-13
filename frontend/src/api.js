import axios from "axios";

// Backend address. Set VITE_API_URL in frontend/.env for other environments.
const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:5000/api";

const api = axios.create({
  baseURL: API_URL,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// If the login token is expired or invalid, clear it and send the user to the login page.
// Flask-JWT-Extended token errors use the key "msg"; normal app errors (like a wrong
// password on /login or /profile/password) use "message", so those do not log the user out.
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status;
    const data = error.response?.data;
    const tokenProblem = (status === 401 || status === 422) && data && data.msg;

    if (tokenProblem && localStorage.getItem("token")) {
      localStorage.removeItem("token");
      localStorage.removeItem("userName");
      if (window.location.pathname !== "/login") {
        window.location.assign("/login");
      }
    }
    return Promise.reject(error);
  }
);

export default api;