import { useState, useCallback, useRef } from 'react';
import apiService from '../services/api';

export const useVedicAI = () => {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [isBackendAvailable, setIsBackendAvailable] = useState(true);
  const abortControllerRef = useRef(null);

  // Check backend availability
  const checkBackendAvailability = useCallback(async () => {
    try {
      const available = await apiService.isBackendAvailable();
      setIsBackendAvailable(available);
      return available;
    } catch (error) {
      setIsBackendAvailable(false);
      return false;
    }
  }, []);

  // Send message to Vedic AI
  const sendMessage = useCallback(async (message, conversationId = null, userId = null, context = null) => {
    setIsLoading(true);
    setError(null);

    // Cancel any ongoing request
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }

    // Create new abort controller
    abortControllerRef.current = new AbortController();

    try {
      const response = await apiService.sendMessage(message, conversationId, userId, context);
      
      setIsBackendAvailable(true);
      return {
        success: true,
        data: {
          message: response.generated_text,
          intent: response.intent,
          confidence: response.confidence,
          style: response.style,
          sources: response.sources || [],
          requiresClarification: false,
          suggestedQuestions: response.suggested_questions || []
        },
        queryId: response.query_id,
        responseId: response.response_id,
        processingTime: response.processing_time,
        modelVersion: response.model_version
      };
    } catch (error) {
      console.error('Vedic AI API Error:', error);
      
      if (error.name === 'AbortError') {
        // Request was cancelled
        return { success: false, cancelled: true };
      }

      setIsBackendAvailable(false);
      
      // Return fallback response when backend is unavailable
      const fallbackResponse = {
        success: false,
        error: error.message,
        fallback: true,
        data: {
          message: "I'm currently unable to connect to the Vedic AI backend. Please ensure the backend server is running and try again. In the meantime, you can explore the topics and features available in the interface.",
          intent: "error",
          confidence: 0.0,
          style: "informative",
          sources: ["Frontend Fallback"],
          requiresClarification: false,
          suggestedQuestions: [
            "Check if the backend server is running",
            "Verify the API connection",
            "Try refreshing the page",
            "Contact support if the issue persists"
          ]
        }
      };

      setError(error.message);
      return fallbackResponse;
    } finally {
      setIsLoading(false);
      abortControllerRef.current = null;
    }
  }, []);

  // Get available topics
  const getTopics = useCallback(async () => {
    try {
      const response = await apiService.getTopics();
      return {
        success: true,
        data: response.data
      };
    } catch (error) {
      console.error('Topics API Error:', error);
      return {
        success: false,
        error: error.message,
        data: { topics: [], categories: [] }
      };
    }
  }, []);

  // Search topics
  const searchTopics = useCallback(async (query, filters = {}) => {
    try {
      const response = await apiService.search(query, filters);
      return {
        success: true,
        data: response
      };
    } catch (error) {
      console.error('Search API Error:', error);
      return {
        success: false,
        error: error.message,
        data: { results: [], totalResults: 0 }
      };
    }
  }, []);

  // Get conversation history
  const getHistory = useCallback(async (userId = null, limit = 10) => {
    try {
      const response = await apiService.getHistory(userId, limit);
      return {
        success: true,
        data: response
      };
    } catch (error) {
      console.error('History API Error:', error);
      return {
        success: false,
        error: error.message,
        data: []
      };
    }
  }, []);

  // Submit feedback
  const submitFeedback = useCallback(async (responseId, userId = null, rating = null, isHelpful = null, feedbackText = null) => {
    try {
      const response = await apiService.submitFeedback(responseId, userId, rating, isHelpful, feedbackText);
      return {
        success: true,
        data: response
      };
    } catch (error) {
      console.error('Feedback API Error:', error);
      return {
        success: false,
        error: error.message
      };
    }
  }, []);

  // Get detailed health status
  const getHealthStatus = useCallback(async () => {
    try {
      const response = await apiService.getDetailedHealth();
      return {
        success: true,
        data: response
      };
    } catch (error) {
      console.error('Health API Error:', error);
      return {
        success: false,
        error: error.message,
        data: { status: 'unhealthy' }
      };
    }
  }, []);

  // Cancel ongoing request
  const cancelRequest = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
  }, []);

  // Clear error
  const clearError = useCallback(() => {
    setError(null);
  }, []);

  return {
    // State
    isLoading,
    error,
    isBackendAvailable,
    
    // Actions
    sendMessage,
    getTopics,
    searchTopics,
    getHistory,
    submitFeedback,
    getHealthStatus,
    checkBackendAvailability,
    cancelRequest,
    clearError
  };
};

export default useVedicAI;

