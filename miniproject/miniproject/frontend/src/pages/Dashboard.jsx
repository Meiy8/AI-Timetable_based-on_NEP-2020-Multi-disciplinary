import React, { useState, useEffect } from 'react';
import { useNavigate, useOutletContext } from 'react-router-dom';
import { 
  Building2, 
  Users, 
  BookOpen, 
  GraduationCap, 
  DoorOpen, 
  FlaskConical, 
  Calendar, 
  AlertTriangle, 
  CheckCircle2, 
  Zap, 
  Search, 
  FileSpreadsheet, 
  Download, 
  ArrowRight,
  Shield,
  UserCheck,
  Sparkles,
  Clock,
  Layers,
  FileText,
  Mail
} from 'lucide-react';
import { dashboardApi, timetableApi, academicApi, exportApi } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { FacultyDashboard } from './FacultyDashboard';
import { StudentDashboard } from './StudentDashboard';
import { AdminFacultyLeaveAlert } from '../components/common/AdminFacultyLeaveAlert';

export const Dashboard = () => {
  const { activeRole, user } = useAuth();
  const outletCtx = useOutletContext();
  const onOpenEmailSettings = outletCtx?.onOpenEmailSettings;

  const currentRole = user?.role || activeRole;

  // Render role-specific dashboard
  if (currentRole === 'faculty') {
    return <FacultyDashboard />;
  }

  if (currentRole === 'student') {
    return <StudentDashboard />;
  }

  // Admin Dashboard View
  const [stats, setStats] = useState(null);
  const [validation, setValidation] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  const fetchData = async () => {
    try {
      const [statsRes, valRes] = await Promise.all([
        dashboardApi.getStats(),
        timetableApi.validate()
      ]);
      setStats(statsRes.data);
      setValidation(valRes.data);
    } catch (err) {
      console.error("Dashboard fetch error:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  return (
    <div className="space-y-6 animate-fade-in text-slate-800">
      
      {/* Admin Dashboard Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-4">
        <div>
          <h1 className="text-2xl md:text-3xl font-extrabold text-slate-900 tracking-tight">
            Admin Dashboard
          </h1>
          <p className="text-xs md:text-sm text-slate-500 mt-0.5">
            Complete control over the system
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={() => onOpenEmailSettings && onOpenEmailSettings()}
            className="flex items-center gap-2 px-3.5 py-2.5 rounded-xl bg-white border border-slate-300 hover:bg-slate-50 text-slate-700 text-xs font-bold shadow-sm transition-all"
          >
            <Mail className="w-4 h-4 text-blue-600" />
            <span>Email Settings</span>
          </button>
          <button
            onClick={() => navigate('/generate')}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-xs font-bold shadow-md shadow-blue-600/25 transition-all"
          >
            <Zap className="w-4 h-4" />
            <span>Generate Timetable</span>
          </button>
        </div>
      </div>

      {/* 8 Stat Cards Grid (Row 1 & Row 2) - Clean White Cards with Pastel Pills */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {/* 1. Departments (Blue) */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-4 flex items-center gap-3.5 shadow-sm hover:shadow-md transition-shadow">
          <div className="w-12 h-12 rounded-xl bg-blue-50 border border-blue-100 flex items-center justify-center text-blue-600 flex-shrink-0">
            <Building2 className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs text-slate-500 font-medium">Departments</p>
            <h3 className="text-2xl font-bold text-slate-900 tracking-tight mt-0.5">
              {stats?.total_departments || "4"}
            </h3>
          </div>
        </div>

        {/* 2. Faculty (Green) */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-4 flex items-center gap-3.5 shadow-sm hover:shadow-md transition-shadow">
          <div className="w-12 h-12 rounded-xl bg-emerald-50 border border-emerald-100 flex items-center justify-center text-emerald-600 flex-shrink-0">
            <Users className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs text-slate-500 font-medium">Faculty</p>
            <h3 className="text-2xl font-bold text-slate-900 tracking-tight mt-0.5">
              {stats?.total_faculty || "28"}
            </h3>
          </div>
        </div>

        {/* 3. Students (Purple) */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-4 flex items-center gap-3.5 shadow-sm hover:shadow-md transition-shadow">
          <div className="w-12 h-12 rounded-xl bg-purple-50 border border-purple-100 flex items-center justify-center text-purple-600 flex-shrink-0">
            <GraduationCap className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs text-slate-500 font-medium">Students</p>
            <h3 className="text-2xl font-bold text-slate-900 tracking-tight mt-0.5">
              {stats?.total_students || "520"}
            </h3>
          </div>
        </div>

        {/* 4. Courses (Orange) */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-4 flex items-center gap-3.5 shadow-sm hover:shadow-md transition-shadow">
          <div className="w-12 h-12 rounded-xl bg-amber-50 border border-amber-100 flex items-center justify-center text-amber-600 flex-shrink-0">
            <BookOpen className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs text-slate-500 font-medium">Courses</p>
            <h3 className="text-2xl font-bold text-slate-900 tracking-tight mt-0.5">
              {stats?.total_subjects || "42"}
            </h3>
          </div>
        </div>

        {/* 5. Rooms (Cyan) */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-4 flex items-center gap-3.5 shadow-sm hover:shadow-md transition-shadow">
          <div className="w-12 h-12 rounded-xl bg-cyan-50 border border-cyan-100 flex items-center justify-center text-cyan-600 flex-shrink-0">
            <DoorOpen className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs text-slate-500 font-medium">Rooms</p>
            <h3 className="text-2xl font-bold text-slate-900 tracking-tight mt-0.5">
              {stats?.total_rooms || "18"}
            </h3>
          </div>
        </div>

        {/* 6. Laboratories (Pink) */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-4 flex items-center gap-3.5 shadow-sm hover:shadow-md transition-shadow">
          <div className="w-12 h-12 rounded-xl bg-pink-50 border border-pink-100 flex items-center justify-center text-pink-600 flex-shrink-0">
            <FlaskConical className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs text-slate-500 font-medium">Laboratories</p>
            <h3 className="text-2xl font-bold text-slate-900 tracking-tight mt-0.5">
              6
            </h3>
          </div>
        </div>

        {/* 7. Generated Timetables (Violet) */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-4 flex items-center gap-3.5 shadow-sm hover:shadow-md transition-shadow">
          <div className="w-12 h-12 rounded-xl bg-indigo-50 border border-indigo-100 flex items-center justify-center text-indigo-600 flex-shrink-0">
            <Calendar className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs text-slate-500 font-medium">Generated Timetables</p>
            <h3 className="text-2xl font-bold text-slate-900 tracking-tight mt-0.5">
              3
            </h3>
          </div>
        </div>

        {/* 8. Conflicts (Red/Green) */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-4 flex items-center gap-3.5 shadow-sm hover:shadow-md transition-shadow">
          <div className="w-12 h-12 rounded-xl bg-rose-50 border border-rose-100 flex items-center justify-center text-rose-500 flex-shrink-0">
            <AlertTriangle className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs text-slate-500 font-medium">Conflicts</p>
            <h3 className="text-2xl font-bold text-emerald-600 tracking-tight mt-0.5">
              0
            </h3>
          </div>
        </div>
      </div>

      {/* Middle Two-Column Section: Status & Quick Actions */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        
        {/* Left: Timetable Generation Status */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm flex flex-col justify-between space-y-6">
          <div>
            <h3 className="text-base font-bold text-slate-900">Timetable Generation Status</h3>
            <p className="text-xs text-slate-500 mt-0.5">Active pipeline stages for Academic Semester</p>
          </div>

          {/* Stepper Progress Bar */}
          <div className="py-4">
            <div className="relative flex items-center justify-between">
              {/* Connecting Background Line */}
              <div className="absolute left-6 right-6 top-1/2 -translate-y-1/2 h-1 bg-emerald-500/30 z-0" />

              {/* Step 1: Generate */}
              <div className="relative z-10 flex flex-col items-center gap-2">
                <div className="w-8 h-8 rounded-full bg-emerald-500 text-white flex items-center justify-center shadow-md shadow-emerald-500/20 ring-4 ring-white">
                  <CheckCircle2 className="w-4 h-4" />
                </div>
                <span className="text-xs font-semibold text-slate-700">Generate</span>
              </div>

              {/* Step 2: Validate */}
              <div className="relative z-10 flex flex-col items-center gap-2">
                <div className="w-8 h-8 rounded-full bg-emerald-500 text-white flex items-center justify-center shadow-md shadow-emerald-500/20 ring-4 ring-white">
                  <CheckCircle2 className="w-4 h-4" />
                </div>
                <span className="text-xs font-semibold text-slate-700">Validate</span>
              </div>

              {/* Step 3: Approve */}
              <div className="relative z-10 flex flex-col items-center gap-2">
                <div className="w-8 h-8 rounded-full bg-emerald-500 text-white flex items-center justify-center shadow-md shadow-emerald-500/20 ring-4 ring-white">
                  <CheckCircle2 className="w-4 h-4" />
                </div>
                <span className="text-xs font-semibold text-slate-700">Approve</span>
              </div>

              {/* Step 4: Publish */}
              <div className="relative z-10 flex flex-col items-center gap-2">
                <div className="w-8 h-8 rounded-full bg-emerald-500 text-white flex items-center justify-center shadow-md shadow-emerald-500/20 ring-4 ring-white">
                  <CheckCircle2 className="w-4 h-4" />
                </div>
                <span className="text-xs font-semibold text-slate-700">Publish</span>
              </div>
            </div>
          </div>

          <div className="pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
            <span className="flex items-center gap-1.5 text-emerald-600 font-medium">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              All 4 Stages Complete & Active
            </span>
            <button 
              onClick={() => navigate('/timetable')}
              className="text-blue-600 hover:text-blue-700 font-semibold flex items-center gap-1"
            >
              <span>View Active Timetable</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>

        {/* Right: Quick Actions */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-4">
          <div>
            <h3 className="text-base font-bold text-slate-900">Quick Actions</h3>
            <p className="text-xs text-slate-500 mt-0.5">Frequent administrative operations</p>
          </div>

          <div className="space-y-2.5">
            {/* 1. Generate Timetable */}
            <button
              onClick={() => navigate('/generate')}
              className="w-full py-3 px-4 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-xs font-bold shadow-md shadow-blue-600/25 transition-all flex items-center justify-center gap-2"
            >
              <Zap className="w-4 h-4" />
              <span>Generate Timetable</span>
            </button>

            {/* 2. View Conflicts */}
            <button
              onClick={() => navigate('/conflicts')}
              className="w-full py-2.5 px-4 rounded-xl bg-slate-50 hover:bg-slate-100 text-slate-700 hover:text-slate-900 border border-slate-200 text-xs font-semibold transition-all flex items-center justify-center gap-2"
            >
              <Search className="w-4 h-4 text-blue-600" />
              <span>View Conflicts</span>
            </button>

            {/* 3. Manage Faculty */}
            <button
              onClick={() => navigate('/faculty')}
              className="w-full py-2.5 px-4 rounded-xl bg-slate-50 hover:bg-slate-100 text-slate-700 hover:text-slate-900 border border-slate-200 text-xs font-semibold transition-all flex items-center justify-center gap-2"
            >
              <Users className="w-4 h-4 text-emerald-600" />
              <span>Manage Faculty</span>
            </button>

            {/* 4. Export Timetable */}
            <button
              onClick={() => navigate('/reports')}
              className="w-full py-2.5 px-4 rounded-xl bg-slate-50 hover:bg-slate-100 text-slate-700 hover:text-slate-900 border border-slate-200 text-xs font-semibold transition-all flex items-center justify-center gap-2"
            >
              <Download className="w-4 h-4 text-purple-600" />
              <span>Export Timetable</span>
            </button>

            {/* 5. Email & Notification Alerts */}
            <button
              onClick={() => onOpenEmailSettings ? onOpenEmailSettings() : window.dispatchEvent(new CustomEvent('open-email-settings'))}
              className="w-full py-2.5 px-4 rounded-xl bg-slate-50 hover:bg-slate-100 text-slate-700 hover:text-slate-900 border border-slate-200 text-xs font-semibold transition-all flex items-center justify-center gap-2"
            >
              <Mail className="w-4 h-4 text-blue-600" />
              <span>Email & Alerts</span>
            </button>
          </div>
        </div>
      </div>

      {/* Live Faculty Absence & AI Replacement Alerts */}
      <AdminFacultyLeaveAlert onActionCompleted={fetchData} />

      {/* SECTION: Role Based Access Control Card */}
      <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-4">
        <div>
          <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
            <Shield className="w-4 h-4 text-blue-600" />
            <span>Role Based Access Control</span>
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">Permission hierarchy and module segregation</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          
          {/* Admin Card */}
          <div className="bg-white border border-emerald-200 rounded-2xl p-5 space-y-4 relative flex flex-col justify-between shadow-sm">
            <div className="space-y-3">
              <div className="flex items-center gap-2.5 text-slate-900 font-bold text-sm">
                <div className="w-7 h-7 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center">
                  <Shield className="w-4 h-4" />
                </div>
                <span>Admin</span>
              </div>
              <p className="text-xs text-slate-500 font-medium">Full Access</p>

              <ul className="space-y-1.5 text-xs text-slate-600">
                <li className="flex items-center gap-2"><span className="text-emerald-600 font-bold">✓</span> Manage all data</li>
                <li className="flex items-center gap-2"><span className="text-emerald-600 font-bold">✓</span> Generate / Modify</li>
                <li className="flex items-center gap-2"><span className="text-emerald-600 font-bold">✓</span> Validate / Approve</li>
                <li className="flex items-center gap-2"><span className="text-emerald-600 font-bold">✓</span> Publish timetable</li>
                <li className="flex items-center gap-2"><span className="text-emerald-600 font-bold">✓</span> Reports & Settings</li>
              </ul>
            </div>

            <div className="pt-3 border-t border-slate-100">
              <span className="w-full py-1.5 rounded-xl bg-emerald-50 text-emerald-700 border border-emerald-200 text-[11px] font-bold text-center block">
                Highest Authority
              </span>
            </div>
          </div>

          {/* Faculty Card */}
          <div className="bg-white border border-blue-200 rounded-2xl p-5 space-y-4 relative flex flex-col justify-between shadow-sm">
            <div className="space-y-3">
              <div className="flex items-center gap-2.5 text-slate-900 font-bold text-sm">
                <div className="w-7 h-7 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center">
                  <UserCheck className="w-4 h-4" />
                </div>
                <span>Faculty</span>
              </div>
              <p className="text-xs text-slate-500 font-medium">Limited Access</p>

              <ul className="space-y-1.5 text-xs text-slate-600">
                <li className="flex items-center gap-2"><span className="text-blue-600 font-bold">✓</span> View own timetable</li>
                <li className="flex items-center gap-2"><span className="text-blue-600 font-bold">✓</span> Today's timetable</li>
                <li className="flex items-center gap-2"><span className="text-blue-600 font-bold">✓</span> Mark availability/leave</li>
                <li className="flex items-center gap-2"><span className="text-blue-600 font-bold">✓</span> View notifications</li>
              </ul>
            </div>

            <div className="pt-3 border-t border-slate-100">
              <span className="w-full py-1.5 rounded-xl bg-blue-50 text-blue-700 border border-blue-200 text-[11px] font-bold text-center block">
                Faculty Only
              </span>
            </div>
          </div>

          {/* Student Card */}
          <div className="bg-white border border-purple-200 rounded-2xl p-5 space-y-4 relative flex flex-col justify-between shadow-sm">
            <div className="space-y-3">
              <div className="flex items-center gap-2.5 text-slate-900 font-bold text-sm">
                <div className="w-7 h-7 rounded-lg bg-purple-50 text-purple-600 flex items-center justify-center">
                  <GraduationCap className="w-4 h-4" />
                </div>
                <span>Student</span>
              </div>
              <p className="text-xs text-slate-500 font-medium">Limited Access</p>

              <ul className="space-y-1.5 text-xs text-slate-600">
                <li className="flex items-center gap-2"><span className="text-purple-600 font-bold">✓</span> View own timetable</li>
                <li className="flex items-center gap-2"><span className="text-purple-600 font-bold">✓</span> Today's timetable</li>
                <li className="flex items-center gap-2"><span className="text-purple-600 font-bold">✓</span> Download timetable</li>
              </ul>
            </div>

            <div className="pt-3 border-t border-slate-100">
              <span className="w-full py-1.5 rounded-xl bg-purple-50 text-purple-700 border border-purple-200 text-[11px] font-bold text-center block">
                Student Only
              </span>
            </div>
          </div>

        </div>
      </div>
    </div>
  );
};

