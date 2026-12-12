import React, { createContext, useContext, useState, useEffect } from 'react';
import { authApi } from '../services/api';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token'));
  const [loading, setLoading] = useState(true);
  const [activeRole, setActiveRole] = useState(null);

  useEffect(() => {
    const initAuth = async () => {
      const savedToken = localStorage.getItem('token');
      if (savedToken) {
        try {
          const res = await authApi.getMe();
          setUser(res.data);
          setActiveRole(res.data.role);
        } catch (err) {
          console.error("Auth session expired", err);
          logout();
        }
      } else {
        setUser(null);
        setActiveRole(null);
      }
      setLoading(false);
    };
    initAuth();
  }, []);

  const login = async (username, password) => {
    const res = await authApi.login({ username, password });
    localStorage.setItem('token', res.data.access_token);
    setToken(res.data.access_token);
    setUser(res.data.user);
    setActiveRole(res.data.user.role);
    return res.data.user;
  };

  const logout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
    setActiveRole(null);
  };

  const switchRole = async (role) => {
    setActiveRole(role);
    try {
      const creds = {
        admin: { username: 'admin', password: 'admin123' },
        faculty: { username: 'faculty', password: 'faculty123' },
        student: { username: 'student', password: 'student123' }
      }[role] || { username: 'admin', password: 'admin123' };

      const res = await authApi.login(creds);
      localStorage.setItem('token', res.data.access_token);
      setToken(res.data.access_token);
      setUser(res.data.user);
    } catch (err) {
      console.warn("Could not automatically switch backend token:", err);
    }
  };

  return (
    <AuthContext.Provider value={{ user, token, loading, activeRole, login, logout, switchRole }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
