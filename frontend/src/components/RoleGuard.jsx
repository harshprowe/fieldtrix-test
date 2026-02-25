/**
 * RoleGuard — conditionally renders children based on role/permission.
 *
 * Usage:
 *   <RoleGuard permission="user:create">
 *     <CreateUserButton />
 *   </RoleGuard>
 *
 *   <RoleGuard maxLevel={3}>
 *     <ManagementPanel />
 *   </RoleGuard>
 *
 * If the user does NOT meet the requirement, children are never mounted
 * (not even rendered invisibly) — this prevents data leakage via the DOM.
 */
import { useAuth } from "../context/AuthContext";

export default function RoleGuard({ permission, maxLevel, children, fallback = null }) {
  const { can, isLevel } = useAuth();

  if (permission && !can(permission))   return fallback;
  if (maxLevel  && !isLevel(maxLevel))  return fallback;

  return children;
}
