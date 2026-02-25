/**
 * ProtectedRoute — Redirects unauthenticated users to /login.
 * Wrap any route that requires authentication with this.
 */
import { Navigate, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function ProtectedRoute() {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) return <div style={styles.splash}>Loading…</div>;

  return user
    ? <Outlet />
    : <Navigate to="/login" state={{ from: location }} replace />;
}

const styles = {
  splash: { display: "flex", justifyContent: "center", alignItems: "center", height: "100vh", fontSize: 18 },
};
