/**
 * useOrgName - Custom hook to fetch and cache organization name
 * Prevents repeated API calls to the same org endpoint
 */
import { useState, useEffect } from "react";
import api from "../api/axios";

const orgCache = new Map();

export function useOrgName(orgId) {
  const [orgName, setOrgName] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!orgId) return;

    // Check cache first
    if (orgCache.has(orgId)) {
      setOrgName(orgCache.get(orgId));
      return;
    }

    setLoading(true);
    api
      .get("/organizations/me")
      .then(({ data }) => {
        const name = data.data?.name || "Unknown";
        orgCache.set(orgId, name);
        setOrgName(name);
      })
      .catch(() => {
        // Fallback if org fetch fails
        setOrgName("Organization");
      })
      .finally(() => setLoading(false));
  }, [orgId]);

  return { orgName, loading };
}
