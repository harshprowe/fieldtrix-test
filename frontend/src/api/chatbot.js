/**
 * Chatbot API Client
 * Handles natural language queries for analytics data
 */
import api from './axios';

/**
 * Send a query to the chatbot
 */
export const sendChatQuery = async (query) => {
  const response = await api.post('/chatbot/query', { query });
  return response.data;
};

/**
 * Get role-based query suggestions
 */
export const getChatSuggestions = async () => {
  const response = await api.get('/chatbot/suggestions');
  return response.data;
};
