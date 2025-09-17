// API service for Vedic AI backend communication
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:3001/api';

class ApiService {
  constructor() {
    this.baseURL = API_BASE_URL;
    this.defaultHeaders = {
      'Content-Type': 'application/json',
    };
  }

  // Generic request method
  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    
    const config = {
      headers: {
        ...this.defaultHeaders,
        ...options.headers,
      },
      ...options,
    };

    // Remove Content-Type for FormData
    if (config.body instanceof FormData) {
      delete config.headers['Content-Type'];
    }

    try {
      const response = await fetch(url, config);
      
      // Handle non-JSON responses
      const contentType = response.headers.get('content-type');
      const isJson = contentType && contentType.includes('application/json');
      
      if (!response.ok) {
        const errorData = isJson ? await response.json() : { message: 'Request failed' };
        throw new ApiError(
          errorData.message || `HTTP ${response.status}`,
          response.status,
          errorData
        );
      }

      return isJson ? await response.json() : response;
    } catch (error) {
      if (error instanceof ApiError) {
        throw error;
      }
      
      // Network or other errors
      throw new ApiError(
        error.message || 'Network error',
        0,
        { originalError: error }
      );
    }
  }

  // Chat API methods
  async sendMessage(message, conversationId = null, userId = null) {
    return this.request('/chat', {
      method: 'POST',
      body: JSON.stringify({
        message,
        conversationId,
        userId,
      }),
    });
  }

  async getTopics() {
    return this.request('/chat/topics');
  }

  async getTopic(topicName) {
    return this.request(`/chat/topic/${encodeURIComponent(topicName)}`);
  }

  async getCategory(categoryName) {
    return this.request(`/chat/category/${encodeURIComponent(categoryName)}`);
  }

  async search(query, filters = {}) {
    return this.request('/chat/search', {
      method: 'POST',
      body: JSON.stringify({
        query,
        filters,
      }),
    });
  }

  async checkHealth() {
    return this.request('/chat/health');
  }

  // Utility method to check if backend is available
  async isBackendAvailable() {
    try {
      await this.checkHealth();
      return true;
    } catch (error) {
      console.warn('Backend not available:', error.message);
      return false;
    }
  }
}

// Custom error class for API errors
class ApiError extends Error {
  constructor(message, status, data = null) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.data = data;
    this.isApiError = true;
  }
}

// Create singleton instance
const apiService = new ApiService();

export default apiService;
export { ApiError };

