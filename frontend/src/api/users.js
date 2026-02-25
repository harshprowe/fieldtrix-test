import api from "./axios";

export const apiListUsers   = (params = {}) => api.get("/users/",            { params });
export const apiGetUser     = (id)           => api.get(`/users/${id}`);
export const apiCreateUser  = (body)         => api.post("/users/",           body);
export const apiUpdateUser  = (id, body)     => api.patch(`/users/${id}`,     body);
export const apiDeleteUser  = (id)           => api.delete(`/users/${id}`);

export const apiListRoles   = ()             => api.get("/roles/");
export const apiMyOrg       = ()             => api.get("/organizations/me");
export const apiListAudit   = (params = {})  => api.get("/audit/",            { params });
