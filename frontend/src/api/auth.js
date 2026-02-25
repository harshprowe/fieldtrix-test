import api from "./axios";

export const apiLogin  = (email, password) =>
  api.post("/auth/login",  { email, password });

export const apiLogout = (refresh_token) =>
  api.post("/auth/logout", { refresh_token });

export const apiMe = () => api.get("/auth/me");
