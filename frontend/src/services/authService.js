import api from './api';

export const authService = {
  async login(username, password) {
    const response = await api.post('/api/login', { username, password });
    if (response.data.token) {
      localStorage.setItem('token', response.data.token);
      localStorage.setItem('user_type', response.data.user_type);
      localStorage.setItem('username', response.data.username);
    }
    return response.data;
  },

  logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('user_type');
    localStorage.removeItem('username');
  },

  isAuthenticated() {
    return !!localStorage.getItem('token');
  },

  getToken() {
    return localStorage.getItem('token');
  },

  getUserType() {
    return localStorage.getItem('user_type');
  },

  getUsername() {
    return localStorage.getItem('username');
  },
};

export default authService;
