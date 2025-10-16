import axios from "axios";

export const BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE || "http://127.0.0.1:8000";

export const api = axios.create({
  baseURL: BASE_URL,
  headers: { "Content-Type": "application/json" },
  withCredentials: true
});

api.interceptors.request.use((config) => {
  const token =
    typeof document !== "undefined"
      ? document.cookie
          .split("; ")
          .find((r) => r.startsWith("token="))
          ?.split("=")[1]
      : null;
  if (token) config.headers.Authorization = `Bearer ${decodeURIComponent(token)}`;
  return config;
});
