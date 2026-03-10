// API Service for PhishGuard Frontend
// Supports environment variable configuration for API URL

const getApiBaseUrl = () => {
  // Try to get from environment variable first, then fall back to localStorage, then default
  if (import.meta.env && import.meta.env.VITE_API_URL) {
    return import.meta.env.VITE_API_URL;
  }

  // Check localStorage for custom API URL (user can set this in settings)
  const storedUrl = localStorage.getItem('apiBaseUrl');
  if (storedUrl) {
    return storedUrl;
  }

  // Default to localhost
  // Default to localhost
  return 'http://localhost:8000';

};

class ApiService {
  constructor() {
    this.baseURL = getApiBaseUrl();
    this.token = localStorage.getItem('authToken');
    this.user = JSON.parse(localStorage.getItem('user') || 'null');
    this.isOnline = true;
    this.connectionListeners = [];
  }

  // Set custom API URL
  setBaseUrl(url) {
    this.baseURL = url;
    localStorage.setItem('apiBaseUrl', url);
  }

  // Get current API URL
  getBaseUrl() {
    return this.baseURL;
  }

  // Check API connection status
  async checkConnection() {
    try {
      const response = await fetch(`${this.baseURL}/health`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
        signal: AbortSignal.timeout(5000) // 5 second timeout
      });
      this.isOnline = response.ok;
      return response.ok;
    } catch (error) {
      this.isOnline = false;
      return false;
    }
  }

  // Add connection status listener
  onConnectionChange(callback) {
    this.connectionListeners.push(callback);
    return () => {
      this.connectionListeners = this.connectionListeners.filter(cb => cb !== callback);
    };
  }

  // Notify all listeners of connection status change
  notifyConnectionChange(status) {
    this.connectionListeners.forEach(callback => callback(status));
  }

  // Set authentication token and user data
  setAuth(token, userData) {
    this.token = token;
    this.user = userData;
    localStorage.setItem('authToken', token);
    localStorage.setItem('user', JSON.stringify(userData));
    // Also set isLoggedIn for Navbar compatibility
    localStorage.setItem('isLoggedIn', 'true');
    localStorage.setItem('userEmail', userData.username || '');
  }

  // Remove authentication
  removeAuth() {
    this.token = null;
    this.user = null;
    localStorage.removeItem('authToken');
    localStorage.removeItem('user');
    localStorage.removeItem('isLoggedIn');
    localStorage.removeItem('userEmail');
    localStorage.removeItem('userRole');
  }

  // Get current user
  getUser() {
    return {
      ...this.user,
      email: this.user?.email || this.user?.username || localStorage.getItem('userEmail'),
      name: this.user?.name || localStorage.getItem('userName') || localStorage.getItem('userEmail'),
      role: this.user?.role || localStorage.getItem('userRole') || 'user'
    };
  }

  // Check if user is admin
  isAdmin() {
    return this.user?.role === 'admin';
  }

  // Check if user is authenticated
  isAuthenticated() {
    return !!this.token;
  }

  // Get authentication headers
  getAuthHeaders(contentType = 'application/json') {
    const headers = {};

    if (contentType) {
      headers['Content-Type'] = contentType;
    }

    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }

    return headers;
  }

  // Generic API request method with improved error handling
  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;

    // Get contentType from options or default to application/json
    const contentType = options.contentType || 'application/json';

    const config = {
      headers: this.getAuthHeaders(contentType),
    };

    // Add other options (method, body, etc.)
    if (options.method) config.method = options.method;
    if (options.body) config.body = options.body;

    try {
      const response = await fetch(url, config);

      if (!response.ok) {
        // Handle different error status codes
        let errorMessage = `Request failed with status ${response.status}`;

        try {
          const errorData = await response.json();
          // detailed error handling for FastAPI validation errors (which are arrays/objects)
          let detail = errorData.detail || errorData.message;
          if (typeof detail === 'object') {
            detail = JSON.stringify(detail);
          }
          errorMessage = detail || errorMessage;
        } catch (e) {
          // If can't parse JSON, use default message
          errorMessage = `HTTP ${response.status}: ${response.statusText}`;
        }

        // Handle specific error cases
        if (response.status === 401) {
          // Unauthorized - token might be expired
          this.removeAuth();
          window.location.href = '/login?reason=session_expired';
          throw new Error('Your session has expired. Please login again.');
        }

        if (response.status === 403) {
          throw new Error('You do not have permission to perform this action.');
        }

        if (response.status === 404) {
          throw new Error('The requested resource was not found.');
        }

        if (response.status >= 500) {
          throw new Error('Server error. Please try again later.');
        }

        throw new Error(errorMessage);
      }

      return await response.json();
    } catch (error) {
      // Network error or other issues
      if (error.name === 'AbortError' || error.name === 'TypeError') {
        this.isOnline = false;
        this.notifyConnectionChange(false);
        throw new Error('Unable to connect to server. Please check your connection.');
      }

      console.error('API Request failed:', error);
      throw error;
    }
  }

  // Health check with connection status
  async healthCheck() {
    try {
      const result = await this.request('/health');
      this.isOnline = true;
      this.notifyConnectionChange(true);
      return { success: true, data: result };
    } catch (error) {
      this.isOnline = false;
      this.notifyConnectionChange(false);
      return { success: false, error: error.message };
    }
  }

  // User authentication - Login
  async login(username, password) {
    try {
      const formData = new URLSearchParams();
      formData.append('username', username);
      formData.append('password', password);

      const response = await fetch(`${this.baseURL}/token`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || 'Login failed');
      }

      const data = await response.json();

      if (data.access_token) {
        // Decode JWT to get user role
        try {
          const tokenPayload = JSON.parse(atob(data.access_token.split('.')[1]));
          const userData = {
            username: tokenPayload.sub,
            role: tokenPayload.role || 'user',
          };
          this.setAuth(data.access_token, userData);
        } catch (e) {
          // If JWT decode fails, still set auth with basic info
          this.setAuth(data.access_token, { username, role: 'user' });
        }
      }

      return data;
    } catch (error) {
      console.error('Login error:', error);
      throw error;
    }
  }

  // User registration
  async register(name, email, password) {
    return this.request('/users/', {
      method: 'POST',
      body: JSON.stringify({
        username: name,
        email: email,
        password: password,
        role: 'user'
      }),
    });
  }


  // Get current user info
  async getCurrentUser() {
    try {
      const userData = await this.request('/users/me');
      // Update stored user data
      this.user = { ...this.user, ...userData };
      localStorage.setItem('user', JSON.stringify(this.user));
      return userData;
    } catch (error) {
      console.error('Failed to get current user:', error);
      // Return cached user if available
      return this.user;
    }
  }


  // Email phishing detection (Text)
  async detectEmail(subject, body) {
    try {
      const result = await this.request('/scan/email', {
        method: 'POST',
        body: JSON.stringify({
          subject: subject,
          body: body
        }),
      });
      console.log('Email scan result:', result);
      return result;
    } catch (error) {
      console.error('Email scan error:', error);
      throw error;
    }
  }

  // Email phishing detection (File Upload)
  async uploadEmailFile(file) {
    try {
      const formData = new FormData();
      formData.append('file', file);

      // Add timeout to prevent hanging
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 30000); // 30 second timeout

      // Note: Do not set Content-Type header manually for FormData, 
      // let the browser set it with the boundary
      try {
        const response = await fetch(`${this.baseURL}/scan/email-upload`, {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${this.token}`,
          },
          body: formData,
          signal: controller.signal
        });

        clearTimeout(timeoutId);

        if (!response.ok) {
          const errorData = await response.json().catch(() => ({}));
          let detail = errorData.detail || 'File upload failed';
          if (typeof detail === 'object') detail = JSON.stringify(detail);
          throw new Error(detail);
        }

        return await response.json();
      } catch (error) {
        clearTimeout(timeoutId);
        if (error.name === 'AbortError') {
          throw new Error('Request timed out. Server took too long to respond.');
        }
        throw error;
      }
    } catch (error) {
      console.error('Email file upload error:', error);
      throw error;
    }
  }

  // URL phishing detection
  async detectUrl(url) {
    try {
      const result = await this.request('/scan/url', {
        method: 'POST',
        body: JSON.stringify({
          url: url
        }),
      });
      console.log('URL scan result:', result);
      return result;
    } catch (error) {
      console.error('URL scan error:', error);
      throw error;
    }
  }


  // Get scan history - only from localStorage (no API endpoint)
  async getScanHistory() {
    try {
      const history = await this.request('/scans/history');
      return history;
    } catch (error) {
      console.warn('Failed to fetch remote history, falling back to local:', error);
      return JSON.parse(localStorage.getItem('scanHistory') || '[]');
    }
  }

  // Save scan (Client-side persistence is now secondary since backend saves it, but keeping for compatibility)
  async saveScan(scanData) {
    const history = JSON.parse(localStorage.getItem('scanHistory') || '[]');
    const newScan = {
      ...scanData,
      id: Date.now(),
      timestamp: new Date().toISOString(),
    };
    history.unshift(newScan);
    localStorage.setItem('scanHistory', JSON.stringify(history.slice(0, 100)));
    return newScan;
  }

  async deleteScanHistory() {
    try {
      await this.request('/scans/all', {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${this.token}`,
        },
      });
      // Also clear local history
      localStorage.removeItem('scanHistory');
      return { success: true };
    } catch (error) {
      console.error('Failed to clear scan history:', error);
      // Even if backend fails, clear local
      localStorage.removeItem('scanHistory');
      throw error;
    }
  }

  // Admin: Get all users
  async getAllUsers() {
    return this.request('/users/');
  }

  // Admin: Get all scans
  async getAllScans() {
    return this.request('/scans/');
  }

  // Get statistics/dashboard data
  async getStats() {
    try {
      return await this.request('/stats');
    } catch (error) {
      // Return mock stats if API fails
      return {
        totalScans: 0,
        threatsDetected: 0,
        safeScans: 0,
        accuracy: 0
      };
    }
  }

  // Check if API is reachable
  async isApiReachable() {
    try {
      const response = await fetch(`${this.baseURL}/health`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
        signal: AbortSignal.timeout(3000)
      });
      return response.ok;
    } catch (error) {
      return false;
    }
  }

  // Authentication methods
  // isAuthenticated and getUser removed (duplicates)

  logout() {
    localStorage.removeItem('isLoggedIn');
    localStorage.removeItem('userEmail');
    localStorage.removeItem('userId');
    localStorage.removeItem('userName');
    localStorage.removeItem('userRole');
  }


}

// Create singleton instance
const apiService = new ApiService();

export default apiService;
