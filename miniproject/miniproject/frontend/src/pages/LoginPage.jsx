import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Calendar, 
  Shield, 
  Eye, 
  EyeOff, 
  Layers, 
  Cpu, 
  AlertTriangle, 
  BarChart3, 
  Loader2
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export const LoginPage = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const { login } = useAuth();
  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      await login(username, password);
      navigate('/');
    } catch (err) {
      if (!err.response) {
        setError("Cannot connect to backend server. Please ensure the backend is running at http://127.0.0.1:8000.");
      } else if (err.response.status >= 500) {
        setError("Backend server error or proxy failure. Please verify the backend is running at http://127.0.0.1:8000.");
      } else {
        setError(err.response?.data?.detail || "Invalid credentials. Please check your username and password.");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen w-full flex flex-col lg:flex-row bg-[#0b1329] font-sans antialiased text-slate-100">
      {/* LEFT PANE - NEP-TIME Hero Banner with Campus Image & Features */}
      <div className="lg:w-7/12 relative flex flex-col justify-between p-8 lg:p-14 overflow-hidden bg-gradient-to-br from-[#0a192f] via-[#0d213f] to-[#081226]">
        {/* Subtle Background Pattern & Glow */}
        <div className="absolute inset-0 opacity-20 bg-[radial-gradient(#38bdf8_1px,transparent_1px)] [background-size:24px_24px] pointer-events-none" />
        <div className="absolute -top-24 -left-24 w-96 h-96 bg-blue-500/15 rounded-full blur-3xl pointer-events-none" />
        <div className="absolute -bottom-24 -right-24 w-96 h-96 bg-cyan-500/10 rounded-full blur-3xl pointer-events-none" />

        {/* Brand Logo Header */}
        <div className="relative z-10 flex items-center gap-3">
          <div className="w-11 h-11 rounded-xl bg-blue-600 flex items-center justify-center text-white shadow-lg shadow-blue-500/30">
            <Calendar className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-2xl font-black tracking-wider text-white">NEP-TIME</h1>
          </div>
        </div>

        {/* Center Main Message */}
        <div className="relative z-10 my-auto py-10 max-w-xl space-y-6">
          <h2 className="text-3xl lg:text-4xl font-extrabold text-white leading-tight tracking-tight">
            AI-Based Timetable Generation System
          </h2>
          <p className="text-base text-slate-300 font-medium">
            for Multidisciplinary Education Structures
          </p>

          {/* Bulleted Feature Badges / Items */}
          <div className="space-y-3.5 pt-2">
            <div className="flex items-center gap-3 text-slate-200">
              <div className="w-8 h-8 rounded-lg bg-blue-500/20 border border-blue-400/30 flex items-center justify-center text-blue-400 flex-shrink-0">
                <Shield className="w-4 h-4" />
              </div>
              <span className="text-sm font-semibold">NEP 2020 Aligned</span>
            </div>

            <div className="flex items-center gap-3 text-slate-200">
              <div className="w-8 h-8 rounded-lg bg-indigo-500/20 border border-indigo-400/30 flex items-center justify-center text-indigo-400 flex-shrink-0">
                <Layers className="w-4 h-4" />
              </div>
              <span className="text-sm font-semibold">Multidisciplinary Courses</span>
            </div>

            <div className="flex items-center gap-3 text-slate-200">
              <div className="w-8 h-8 rounded-lg bg-cyan-500/20 border border-cyan-400/30 flex items-center justify-center text-cyan-400 flex-shrink-0">
                <Cpu className="w-4 h-4" />
              </div>
              <span className="text-sm font-semibold">Smart Scheduling</span>
            </div>

            <div className="flex items-center gap-3 text-slate-200">
              <div className="w-8 h-8 rounded-lg bg-rose-500/20 border border-rose-400/30 flex items-center justify-center text-rose-400 flex-shrink-0">
                <AlertTriangle className="w-4 h-4" />
              </div>
              <span className="text-sm font-semibold">Conflict Detection</span>
            </div>

            <div className="flex items-center gap-3 text-slate-200">
              <div className="w-8 h-8 rounded-lg bg-emerald-500/20 border border-emerald-400/30 flex items-center justify-center text-emerald-400 flex-shrink-0">
                <BarChart3 className="w-4 h-4" />
              </div>
              <span className="text-sm font-semibold">Optimized Timetable</span>
            </div>
          </div>
        </div>

        {/* Footer Note */}
        <div className="relative z-10 text-xs text-slate-400 font-mono">
          © 2026 NEP-TIME • AI Constraint Optimization Platform
        </div>
      </div>

      {/* RIGHT PANE - Clean Login Card */}
      <div className="lg:w-5/12 flex items-center justify-center p-6 lg:p-12 bg-[#091122]">
        <div className="w-full max-w-md bg-white text-slate-800 rounded-3xl p-8 lg:p-10 shadow-2xl space-y-6">
          
          <div className="space-y-1">
            <h3 className="text-2xl font-bold text-slate-900 tracking-tight">Welcome Back</h3>
            <p className="text-sm text-slate-500">Sign in to your account</p>
          </div>


          {error && (
            <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-red-600 text-xs font-medium">
              {error}
            </div>
          )}

          {/* Form */}
          <form onSubmit={handleLogin} className="space-y-4 text-xs">
            <div>
              <label className="block text-slate-700 font-semibold mb-1.5">
                Username, Email, or ID
              </label>
              <input
                type="text"
                required
                value={username}
                onChange={e => setUsername(e.target.value)}
                placeholder="Enter your username, email, or institutional ID"
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3.5 py-2.5 text-sm text-slate-900 focus:bg-white focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 focus:outline-none transition-all placeholder:text-slate-400"
              />
            </div>

            <div>
              <label className="block text-slate-700 font-semibold mb-1.5">Password</label>
              <div className="relative">
                <input
                  type={showPassword ? "text" : "password"}
                  required
                  value={password}
                  onChange={e => setPassword(e.target.value)}
                  placeholder="Enter your password"
                  className="w-full bg-slate-50 border border-slate-200 rounded-xl pl-3.5 pr-10 py-2.5 text-sm text-slate-900 focus:bg-white focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 focus:outline-none transition-all placeholder:text-slate-400"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-3 text-slate-400 hover:text-slate-600"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>

            <div className="flex items-center justify-between pt-1">
              <label className="flex items-center gap-2 cursor-pointer text-slate-600 font-medium text-xs">
                <input
                  type="checkbox"
                  checked={rememberMe}
                  onChange={e => setRememberMe(e.target.checked)}
                  className="w-4 h-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                />
                <span>Remember me</span>
              </label>
              <a 
                href="#forgot" 
                onClick={(e) => { e.preventDefault(); alert("Please contact the administrator or academic cell to reset your password."); }} 
                className="text-blue-600 hover:text-blue-700 font-medium text-xs"
              >
                Forgot password?
              </a>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-sm shadow-lg shadow-blue-600/30 transition-all flex items-center justify-center gap-2 disabled:opacity-50"
            >
              {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : null}
              <span>Sign In</span>
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};
