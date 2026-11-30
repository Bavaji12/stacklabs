import { createContext, useContext, useState, useEffect, useCallback } from 'react';
import api from '../services/api';

const AuthContext = createContext(null);

const DEFAULT_WORKSPACE_USER = {
  id: 1,
  full_name: 'Alice Admin',
  email: 'admin@stacklab.dev',
  role: 'ADMIN',
  is_active: true,
};

export function AuthProvider({ children }) {
  const [user, setUser] = useState(DEFAULT_WORKSPACE_USER);
  const [loading, setLoading] = useState(true);

  const initSession = useCallback(async () => {
    try {
      let token = localStorage.getItem('access_token');
      if (!token) {
        const loginRes = await api.post('/auth/login', {
          email: 'admin@stacklab.dev',
          password: 'Password@123',
        });
        token = loginRes.data.access_token;
        localStorage.setItem('access_token', token);
      }
      const meRes = await api.get('/auth/me');
      setUser(meRes.data);
    } catch {
      // Keep default workspace user so dashboard still renders even if API is offline
      setUser(DEFAULT_WORKSPACE_USER);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    initSession();
  }, [initSession]);

  const logout = () => {
    localStorage.removeItem('access_token');
    setUser(DEFAULT_WORKSPACE_USER);
  };

  return (
    <AuthContext.Provider value={{ user, loading, logout, refreshUser: initSession }}>
      {loading ? (
        <div className="min-h-screen flex items-center justify-center bg-slate-50">
          <div className="animate-spin rounded-full h-8 w-8 border-2 border-indigo-600 border-t-transparent" />
        </div>
      ) : (
        children
      )}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
