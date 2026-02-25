/**
 * AuthContext
 * Provides: user, permissions, roleLevel, login(), logout(), loading
 *
 * On mount: attempts to restore session from localStorage access token.
 * On 401: tries silent token refresh once, then clears session.
 */
import { createContext, useContext, useState, useEffect, useCallback } from "react";
import api from "../api/axios";
import { apiLogin, apiLogout, apiMe } from "../api/auth";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser]               = useState(null);
  const [permissions, setPermissions] = useState([]);
  const [loading, setLoading]         = useState(true);

  // ── Restore session on mount ─────────────────────────────────────────────
  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (!token) { setLoading(false); return; }

    apiMe()
      .then(({ data }) => {
        setUser(data.data);
        setPermissions(data.data.permissions || []);
      })
      .catch(() => {
        // Token expired or invalid — clear storage
        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");
      })
      .finally(() => setLoading(false));
  }, []);

  // ── Login ─────────────────────────────────────────────────────────────────
  const login = useCallback(async (email, password) => {
    const { data } = await apiLogin(email, password);
    localStorage.setItem("access_token",  data.data.access_token);
    localStorage.setItem("refresh_token", data.data.refresh_token);
    setUser(data.data.user);
    setPermissions(data.data.user.role?.permissions || []);
    return data.data.user;
  }, []);

  // ── Logout ────────────────────────────────────────────────────────────────
  const logout = useCallback(async () => {
    const refresh = localStorage.getItem("refresh_token");
    try { await apiLogout(refresh); } catch (_) { /* ignore */ }
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    setUser(null);
    setPermissions([]);
  }, []);

  // ── Permission helpers ────────────────────────────────────────────────────
  const can    = useCallback((perm) => permissions.includes(perm), [permissions]);
  const isLevel = useCallback((maxLevel) => (user?.role?.level ?? 99) <= maxLevel, [user]);

  return (
    <AuthContext.Provider value={{ user, permissions, loading, login, logout, can, isLevel }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside <AuthProvider>");
  return ctx;
};
