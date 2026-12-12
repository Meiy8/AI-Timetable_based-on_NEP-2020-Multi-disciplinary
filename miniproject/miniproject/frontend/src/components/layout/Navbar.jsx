import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Menu, 
  Bell, 
  ChevronDown, 
  User, 
  Shield, 
  Users, 
  GraduationCap, 
  LogOut, 
  Database,
  Loader2,
  Calendar,
  Sparkles,
  Mail
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';

export const Navbar = ({ toggleSidebar, onOpenEmailSettings }) => {
  const { user, activeRole, logout } = useAuth();
  const [profileDropdownOpen, setProfileDropdownOpen] = useState(false);
  const navigate = useNavigate();

  const currentRole = user?.role || activeRole || 'admin';

  const getUserDisplayName = () => {
    if (user?.full_name) return user.full_name;
    if (user?.username) return user.username;
    if (currentRole === 'faculty') return 'Faculty Member';
    if (currentRole === 'student') return 'Student';
    return 'Administrator';
  };

  const getUserInitials = () => {
    if (user?.full_name) {
      const parts = user.full_name.trim().split(/\s+/);
      return parts.map(n => n[0]).slice(0, 2).join('').toUpperCase();
    }
    return currentRole === 'faculty' ? 'FA' : currentRole === 'student' ? 'ST' : 'AD';
  };

  const handleLogout = () => {
    setProfileDropdownOpen(false);
    logout();
    navigate('/login');
  };

  return (
    <header className="h-16 bg-[#0a1526] border-b border-slate-800 px-4 md:px-6 flex items-center justify-between sticky top-0 z-30 select-none">
      {/* Left side: Hamburger Toggle and Scheduler badge */}
      <div className="flex items-center gap-3">
        <button
          onClick={toggleSidebar}
          className="p-2 rounded-lg text-slate-300 hover:text-white hover:bg-slate-800 transition-colors"
          title="Toggle Navigation Sidebar"
        >
          <Menu className="w-5 h-5" />
        </button>

        <div className="hidden sm:flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-400 text-xs font-mono">
          <Sparkles className="w-3.5 h-3.5" />
          <span>NEP 2020 AI Scheduler Active</span>
        </div>
      </div>

      {/* Right side: Notification Bell, Profile Avatar */}
      <div className="flex items-center gap-3 md:gap-4">
        
        {/* Notification Bell (Opens Email & Notification Settings) */}
        <div className="relative">
          <button 
            onClick={() => {
              if (onOpenEmailSettings) {
                onOpenEmailSettings();
              } else {
                window.dispatchEvent(new CustomEvent('open-email-settings'));
              }
            }}
            className="p-2 rounded-xl text-slate-300 hover:text-white hover:bg-slate-800 transition-colors relative"
            title="Email Settings & Notification History"
          >
            <Bell className="w-5 h-5" />
            <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-blue-500 ring-2 ring-[#0a1526]" />
          </button>
        </div>

        {/* Profile Avatar & Dropdown Menu */}
        <div className="relative">
          <button
            onClick={() => setProfileDropdownOpen(!profileDropdownOpen)}
            className="flex items-center gap-2.5 pl-2 pr-1 py-1 rounded-xl hover:bg-slate-800 transition-all text-slate-200"
          >
            <div className="w-8 h-8 rounded-full bg-blue-600 border border-blue-400/30 flex items-center justify-center text-white text-xs font-bold shadow-md shadow-blue-500/20">
              {getUserInitials()}
            </div>
            <span className="text-xs font-semibold hidden sm:inline-block max-w-[140px] truncate">
              {getUserDisplayName()}
            </span>
            <ChevronDown className="w-3.5 h-3.5 text-slate-400" />
          </button>

          {profileDropdownOpen && (
            <div 
              className="absolute right-0 mt-2 w-56 bg-[#0a1526] border border-slate-800 rounded-2xl shadow-2xl py-2 z-50 text-xs text-slate-300 animate-fade-in"
              onMouseLeave={() => setProfileDropdownOpen(false)}
            >
              <div className="px-4 py-2 border-b border-slate-800">
                <p className="font-bold text-white text-sm truncate">{getUserDisplayName()}</p>
                <p className="text-[11px] text-slate-400 capitalize">{currentRole} Account</p>
                {user?.email && <p className="text-[10px] text-slate-500 truncate mt-0.5">{user.email}</p>}
              </div>

              <div className="py-1">
                <button
                  onClick={() => {
                    setProfileDropdownOpen(false);
                    if (onOpenEmailSettings) {
                      onOpenEmailSettings();
                    } else {
                      window.dispatchEvent(new CustomEvent('open-email-settings'));
                    }
                  }}
                  className="w-full px-4 py-2 text-left hover:bg-slate-800 flex items-center gap-2 text-blue-400 font-medium"
                >
                  <Mail className="w-3.5 h-3.5" />
                  <span>Email Settings & Alerts</span>
                </button>
                <button
                  onClick={handleLogout}
                  className="w-full px-4 py-2 text-left text-rose-400 hover:bg-rose-500/10 flex items-center gap-2 font-medium"
                >
                  <LogOut className="w-3.5 h-3.5" />
                  <span>Logout</span>
                </button>
              </div>
            </div>
          )}
        </div>

      </div>
    </header>
  );
};
