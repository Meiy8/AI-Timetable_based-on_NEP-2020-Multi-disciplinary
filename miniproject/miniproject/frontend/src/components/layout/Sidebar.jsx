import React, { useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { 
  Calendar, 
  LayoutDashboard, 
  Building2, 
  BookOpen, 
  Users, 
  GraduationCap, 
  DoorOpen, 
  Clock, 
  Cpu, 
  AlertTriangle, 
  CalendarCheck, 
  BarChart3, 
  Settings, 
  Bell, 
  Download, 
  User, 
  ChevronDown, 
  LogOut, 
  Menu, 
  X,
  FileSpreadsheet,
  Mail
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';

export const Sidebar = ({ isOpen, toggleSidebar, onOpenEmailSettings }) => {
  const { user, activeRole, logout } = useAuth();
  const navigate = useNavigate();
  const [timetableSubmenuOpen, setTimetableSubmenuOpen] = useState(true);

  const currentRole = user?.role || activeRole || 'admin';

  return (
    <aside 
      className={`fixed lg:static inset-y-0 left-0 z-40 w-64 bg-[#0a1526] border-r border-slate-800 text-slate-300 flex flex-col transition-all duration-300 ${
        isOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
      }`}
    >
      {/* Top Brand Area */}
      <div className="h-16 px-5 flex items-center justify-between border-b border-slate-800/80 bg-[#07101f]">
        <NavLink to="/" className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center text-white shadow-md shadow-blue-600/30">
            <Calendar className="w-4 h-4" />
          </div>
          <span className="font-bold text-lg text-white tracking-wide">NEP-TIME</span>
        </NavLink>
        <button 
          onClick={toggleSidebar}
          className="lg:hidden text-slate-400 hover:text-white"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      {/* Navigation Menus based on Active Role */}
      <div className="flex-1 overflow-y-auto py-4 px-3 space-y-1 text-xs select-none">
        {currentRole === 'faculty' ? (
          <>
            <NavLink
              to="/"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <LayoutDashboard className="w-4 h-4" />
              <span>Dashboard</span>
            </NavLink>

            <NavLink
              to="/my-timetable"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <Calendar className="w-4 h-4" />
              <span>My Timetable</span>
            </NavLink>

            <NavLink
              to="/today-timetable"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <Clock className="w-4 h-4" />
              <span>Today's Timetable</span>
            </NavLink>

            <NavLink
              to="/mark-availability"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <CalendarCheck className="w-4 h-4" />
              <span>Mark Availability</span>
            </NavLink>

            <NavLink
              to="/notifications"
              className={({ isActive }) => `flex items-center justify-between px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <div className="flex items-center gap-3">
                <Bell className="w-4 h-4" />
                <span>Notifications</span>
              </div>
              <span className="w-5 h-5 rounded-full bg-rose-500 text-white text-[10px] font-bold flex items-center justify-center">
                2
              </span>
            </NavLink>

            <button
              onClick={() => {
                if (onOpenEmailSettings) onOpenEmailSettings();
                window.dispatchEvent(new CustomEvent('open-email-settings'));
              }}
              className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all text-slate-300 hover:bg-slate-800/60 hover:text-white text-left"
            >
              <Mail className="w-4 h-4 text-blue-400" />
              <span>Email & Alerts</span>
            </button>

            <NavLink
              to="/downloads"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <Download className="w-4 h-4" />
              <span>Downloads</span>
            </NavLink>

            <NavLink
              to="/profile"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <User className="w-4 h-4" />
              <span>Profile</span>
            </NavLink>
          </>
        ) : currentRole === 'student' ? (
          <>
            <NavLink
              to="/"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <LayoutDashboard className="w-4 h-4" />
              <span>Dashboard</span>
            </NavLink>

            <NavLink
              to="/my-timetable"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <Calendar className="w-4 h-4" />
              <span>My Timetable</span>
            </NavLink>

            <NavLink
              to="/today-timetable"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <Clock className="w-4 h-4" />
              <span>Today's Timetable</span>
            </NavLink>

            <NavLink
              to="/notifications"
              className={({ isActive }) => `flex items-center justify-between px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <div className="flex items-center gap-3">
                <Bell className="w-4 h-4" />
                <span>Notifications</span>
              </div>
            </NavLink>

            <NavLink
              to="/downloads"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <Download className="w-4 h-4" />
              <span>Downloads</span>
            </NavLink>

            <NavLink
              to="/profile"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <User className="w-4 h-4" />
              <span>Profile</span>
            </NavLink>

            <button
              onClick={() => {
                if (onOpenEmailSettings) onOpenEmailSettings();
                window.dispatchEvent(new CustomEvent('open-email-settings'));
              }}
              className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all text-slate-300 hover:bg-slate-800/60 hover:text-white text-left"
            >
              <Mail className="w-4 h-4 text-emerald-400" />
              <span>Email & Alerts</span>
            </button>
          </>
        ) : (
          /* Admin Navigation */
          <>
            <NavLink
              to="/"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <LayoutDashboard className="w-4 h-4" />
              <span>Dashboard</span>
            </NavLink>

            <NavLink
              to="/departments"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <Building2 className="w-4 h-4" />
              <span>Departments</span>
            </NavLink>

            <NavLink
              to="/subjects"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <BookOpen className="w-4 h-4" />
              <span>Courses</span>
            </NavLink>

            <NavLink
              to="/faculty"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <Users className="w-4 h-4" />
              <span>Faculty</span>
            </NavLink>

            <NavLink
              to="/students"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <GraduationCap className="w-4 h-4" />
              <span>Students</span>
            </NavLink>

            <NavLink
              to="/rooms"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <DoorOpen className="w-4 h-4" />
              <span>Rooms & Labs</span>
            </NavLink>

            {/* Timetable Collapsible Section */}
            <div className="pt-1">
              <button
                type="button"
                onClick={() => setTimetableSubmenuOpen(!timetableSubmenuOpen)}
                className="w-full flex items-center justify-between px-3 py-2.5 rounded-xl font-medium text-slate-300 hover:bg-slate-800/60 hover:text-white transition-all"
              >
                <div className="flex items-center gap-3">
                  <Calendar className="w-4 h-4 text-blue-400" />
                  <span className="font-semibold text-white">Timetable</span>
                </div>
                <ChevronDown className={`w-3.5 h-3.5 transition-transform duration-200 ${timetableSubmenuOpen ? 'rotate-180' : ''}`} />
              </button>

              {timetableSubmenuOpen && (
                <div className="ml-4 pl-3 border-l border-slate-800 space-y-1 mt-1">
                  <NavLink
                    to="/timetable"
                    className={({ isActive }) => `flex items-center gap-2 px-2.5 py-2 rounded-lg font-medium transition-all ${
                      isActive ? 'text-blue-400 bg-blue-500/10 font-bold' : 'text-slate-400 hover:text-slate-200'
                    }`}
                  >
                    <span>College Timetable</span>
                  </NavLink>

                  <NavLink
                    to="/generate"
                    className={({ isActive }) => `flex items-center gap-2 px-2.5 py-2 rounded-lg font-medium transition-all ${
                      isActive ? 'text-blue-400 bg-blue-500/10 font-bold' : 'text-slate-400 hover:text-slate-200'
                    }`}
                  >
                    <span>Generate Timetable</span>
                  </NavLink>

                  <NavLink
                    to="/conflicts"
                    className={({ isActive }) => `flex items-center gap-2 px-2.5 py-2 rounded-lg font-medium transition-all ${
                      isActive ? 'text-blue-400 bg-blue-500/10 font-bold' : 'text-slate-400 hover:text-slate-200'
                    }`}
                  >
                    <span>Conflict Detection</span>
                  </NavLink>

                  <NavLink
                    to="/availability"
                    className={({ isActive }) => `flex items-center gap-2 px-2.5 py-2 rounded-lg font-medium transition-all ${
                      isActive ? 'text-blue-400 bg-blue-500/10 font-bold' : 'text-slate-400 hover:text-slate-200'
                    }`}
                  >
                    <span>Faculty Availability</span>
                  </NavLink>
                </div>
              )}
            </div>

            <NavLink
              to="/reports"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <BarChart3 className="w-4 h-4" />
              <span>Reports</span>
            </NavLink>

            <NavLink
              to="/versions"
              className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all ${
                isActive ? 'bg-blue-600 text-white shadow-sm' : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
              }`}
            >
              <Settings className="w-4 h-4" />
              <span>Settings</span>
            </NavLink>

            <button
              onClick={onOpenEmailSettings}
              className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium transition-all text-slate-300 hover:bg-slate-800/60 hover:text-white text-left"
            >
              <Mail className="w-4 h-4 text-blue-400" />
              <span>Email Settings</span>
            </button>
          </>
        )}
      </div>

      {/* User Footer / Logout */}
      <div className="p-3 border-t border-slate-800/80 bg-[#07101f] flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-full bg-blue-600 flex items-center justify-center font-bold text-white text-xs">
            {user?.full_name 
              ? user.full_name.trim().split(/\s+/).map(n => n[0]).slice(0, 2).join('').toUpperCase()
              : currentRole === 'faculty' ? 'FA' : currentRole === 'student' ? 'ST' : 'AD'}
          </div>
          <div className="text-xs truncate max-w-[110px]">
            <p className="font-semibold text-white truncate">
              {user?.full_name || (currentRole === 'faculty' ? 'Faculty Member' : currentRole === 'student' ? 'Student' : 'Administrator')}
            </p>
            <p className="text-[10px] text-slate-400 capitalize">{currentRole} Role</p>
          </div>
        </div>

        <button
          onClick={() => {
            logout();
            navigate('/login');
          }}
          title="Sign Out"
          className="p-1.5 rounded-lg text-slate-400 hover:text-rose-400 hover:bg-rose-500/10 transition-colors"
        >
          <LogOut className="w-4 h-4" />
        </button>
      </div>
    </aside>
  );
};
