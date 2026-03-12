/**
 * Analytics API Client
 * Fetches organization-specific dashboard data from backend
 */
import api from './axios';

/**
 * Get overall dashboard statistics
 * Returns user count, activities, appointments for the org
 */
export const getDashboardStats = async () => {
  const response = await api.get('/analytics/dashboard');
  return response.data;
};

/**
 * Get user distribution by role (for pie charts)
 * Returns: [{ name: "Role Name", value: count }]
 */
export const getUserDistribution = async () => {
  const response = await api.get('/analytics/users/distribution');
  return response.data;
};

/**
 * Get all users grouped by role
 */
export const getUsersByRole = async () => {
  const response = await api.get('/analytics/users/by-role');
  return response.data;
};

/**
 * Get recent activity logs
 */
export const getRecentActivities = async () => {
  const response = await api.get('/analytics/activities/recent');
  return response.data;
};

/**
 * Get activity breakdown by type (for pie charts)
 * Returns: [{ name: "Activity Type", value: count }]
 */
export const getActivityBreakdown = async () => {
  const response = await api.get('/analytics/activities/breakdown');
  return response.data;
};

/**
 * Get team hierarchy
 */
export const getTeamHierarchy = async () => {
  const response = await api.get('/analytics/team/hierarchy');
  return response.data;
};

/**
 * Get quarterly revenue trend (org-specific)
 */
export const getQuarterlyRevenue = async () => {
  const response = await api.get('/analytics/revenue/quarterly');
  return response.data;
};

/**
 * Get zone comparison data (org-specific)
 */
export const getZoneComparison = async () => {
  const response = await api.get('/analytics/zones/comparison');
  return response.data;
};

/**
 * Get sales rep personal statistics (org-specific)
 */
export const getRepStats = async () => {
  const response = await api.get('/analytics/rep/my-stats');
  return response.data;
};

/**
 * Get weekly activity trend for sales rep (org-specific)
 */
export const getRepWeeklyActivity = async () => {
  const response = await api.get('/analytics/rep/weekly-activity');
  return response.data;
};

/**
 * Get monthly performance for sales rep (org-specific)
 */
export const getRepMonthlyPerformance = async () => {
  const response = await api.get('/analytics/rep/monthly-performance');
  return response.data;
};

/**
 * Get activity breakdown for sales rep (org-specific)
 */
export const getRepActivityBreakdown = async () => {
  const response = await api.get('/analytics/rep/activity-breakdown');
  return response.data;
};

/**
 * Get today's schedule for sales rep (org-specific)
 */
export const getRepTodaySchedule = async () => {
  const response = await api.get('/analytics/rep/today-schedule');
  return response.data;
};

/**
 * Get recent activity log for sales rep (org-specific)
 */
export const getRepRecentActivities = async () => {
  const response = await api.get('/analytics/rep/recent-activities');
  return response.data;
};

/**
 * Get detailed monthly performance for sales rep (org-specific)
 */
export const getRepMonthlyPerformanceDetailed = async () => {
  const response = await api.get('/analytics/rep/monthly-performance-detailed');
  return response.data;
};



